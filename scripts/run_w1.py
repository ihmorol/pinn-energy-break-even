"""Run the whole W1 main run from one settings file, and make each choice between runs by the approved rules.

Order: solver check, references, classical sweep, prediction, seed-0 search, full training, accuracy gates, query trials,
analysis. The prediction comes before any training, so its check against the trials is blind. Each step is one call of another script. Its config is written from the settings and the records so
far, committed, and run through run_queue.py, which commits the record. The state is the records, so after any stop, a
power cut included, the same command carries on from the first step not done. The step that was cut off is recorded as
stopped and starts again. A training that diverged is a result and is not repeated; any other failed step stops the run.
A step that failed three times on the same code is not tried again, so an automatic restart cannot waste energy on it.

After each step its files (models, curves, trials, power trace; not the large reference arrays) are copied to
experiments/<settings name>/<run-id>/, runs.csv there gets one row per run, and the branch is pushed, so the data are
also off this PC.

Choices (docs/research-plan.md Sec. 8):
- recipe, per target: the lowest training energy among those whose worst validation error is within safety times the
  target, otherwise the lowest validation error;
- deployed seed: the lowest validation error of the three. All three are gated, because the pass rate needs them, but
  only the deployed seed decides whether the PINN passes;
- PINN trials only at a target that both methods passed. The classical solver is measured wherever it passed, as in W0;
- the trials of one target are one group, run in one go. A group that a stop cut in two is run again as a new group.
"""

import argparse
import contextlib
import csv
import ctypes
import json
import math
import os
import shutil
import socket
import subprocess
import sys
import tomllib
from pathlib import Path

import run_queue
from pinn_energy_break_even import measure
from predict_break_even import artifact, cost

SHARED = ("problem", "params", "grid_out")
# Larger files stay under outputs/: only references.npz is.
MAX_COPY_BYTES = 5_000_000
# Any fixed local port: holding it keeps a second copy of this script from starting on the same PC.
PORT = 47613
MAX_FAILURES = 3


def toml_value(value):
    # A JSON string, number, boolean or list is also a TOML value; a table needs its own form.
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{k} = {toml_value(v)}" for k, v in value.items()) + " }"
    if isinstance(value, list) and value and isinstance(value[0], dict):
        return "[" + ", ".join(map(toml_value, value)) + "]"
    return json.dumps(value)


def toml(tables):
    return "".join(
        f"\n[{name}]\n" + "".join(f"{key} = {toml_value(value)}\n" for key, value in table.items())
        for name, table in tables.items()
    )


def pick_recipe(tuned, limit, energy):
    """Name of the recipe for an error limit from tuned (name -> (record, validation error)); None when all diverged."""
    ok = {name: r for name, (r, error) in tuned.items() if error is not None and error <= limit}
    if ok:
        return min(ok, key=lambda name: energy(ok[name]))
    finished = {name: error for name, (_, error) in tuned.items() if error is not None}
    return min(finished, key=finished.get, default=None)


def passed(record):
    return record["accuracy"]["passes"] is True


def block_size(per_query_s, t, n_heldout):
    """Queries per block: the smallest multiple of the held-out count that should last margin * min_block_s.

    Where one pass over the held-out set would last longer than max_block_s, a block takes only as many queries as
    margin * min_block_s needs. Every block draws its own random order, so the blocks still cover different pairs.
    """
    k = math.ceil(t["margin"] * t["min_block_s"] / per_query_s)
    whole = n_heldout * math.ceil(k / n_heldout)
    return k if whole * per_query_s > t.get("max_block_s", math.inf) else whole


class Study:
    """The settings, the repository root and the steps run so far."""

    def __init__(self, path, root):
        self.root, self.settings = root, path.relative_to(root).as_posix()
        self.cfg, self.name = tomllib.loads(path.read_text(encoding="utf-8")), path.stem
        self.counters = self.source("analyze")["analysis"]["counters"]
        self.settled = {}

    def source(self, key):
        return tomllib.loads((self.root / self.cfg["sources"][key]).read_text(encoding="utf-8"))

    def energy(self, window):
        return cost(window, "J", self.counters)

    def result(self, step):
        """The record that settles this step: a completed one, or a training that diverged."""
        done = run_queue.done_record(step, self.root)
        if done or step["script"] != "train_pinn":
            return done
        return next((
            r for r in run_queue.records(self.root)
            if (r["config_path"], r["training_seed"]) == (step["config"], step["seed"])
            and r["training"]["stop_reason"] == "diverged"
        ), None)

    def mine(self, prefix=""):
        """Every record of this run so far, or those whose step name starts with prefix."""
        return [r for r in run_queue.records(self.root) if r["config_path"].startswith(f"configs/{self.name}-{prefix}")]

    def check_limits(self, label, budget_s):
        """Stop before a step that the cap does not cover, or when the research plan changed during the run."""
        mine = self.mine()
        windows = [r["measurement"]["run"] for r in mine if r["measurement"]["run"]["elapsed_s"] is not None]
        hours = (sum(w["elapsed_s"] for w in windows) + budget_s) / 3600
        kilojoules = sum(self.energy(w) for w in windows if w["energy_j"]) / 1000
        cap = self.cfg["cap"]
        if hours > cap["hours"] or kilojoules > cap["kilojoules"]:
            sys.exit(f"{label}: the cap is reached ({hours:.2f} of {cap['hours']} h with this step's budget, "
                     f"{kilojoules:.0f} of {cap['kilojoules']} kJ)")
        if len({r["protocol"]["commit"] for r in mine}) > 1:
            sys.exit(f"{label}: the research plan changed during the run, so analyze.py would refuse the records")

    def step(self, name, script, tables, seed=None):
        """Write and commit configs/<settings name>-<name>.toml, run the script on it, and return its record."""
        config = f"configs/{self.name}-{name}.toml"
        text = f"# Written by scripts/run_w1.py from {self.settings}; do not edit.\n" + toml(
            {**tables, **{key: self.cfg[key] for key in SHARED}})
        path = self.root / config
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8", newline="\n")
        # Checked apart from the write: a stop between the two leaves the file uncommitted.
        if config in run_queue.uncommitted(self.root):
            run_queue.git(self.root, "add", "--", config)
            run_queue.git(self.root, "commit", "-q", "-m", f"chore: add W1 run config {name}", "--", config)
        budget_s = tables["train"]["budget_s"] if "train" in tables else 0.0
        return self.run({"script": script, "config": config, "seed": seed, "since": None}, budget_s)

    def run(self, step, budget_s=0.0):
        label = f"{step['script']} {step['config']}" + ("" if step["seed"] is None else f" seed {step['seed']}")
        record = self.result(step)
        if record is None:
            self.check_limits(label, budget_s)
            code = run_queue.git(run_queue.CODE, "log", "-1", "--format=%H", "--", "src", "scripts")
            failed = [r for r in self.mine() if r["status"] == "failed" and r["config_path"] == step["config"]
                      and r["training_seed"] in (None, step["seed"]) and run_queue.on_or_after(r["git_commit"], code)]
            if len(failed) >= MAX_FAILURES:
                sys.exit(f"{label}: failed {len(failed)} times on this code ({failed[-1]['failure_or_stop_reason']}); "
                         "it runs again only after a change under src or scripts")
            code, interrupted, _ = run_queue.attempt(step, self.root, label)
            record = self.result(step)
            if interrupted or record is None:
                self.save()
                sys.exit(f"{label}: exit code {code}; the run stops here. Find the cause, then call the same command")
        print(f"{label}: {record['run_id']} ({record['status']})", flush=True)
        for warning in record["warnings"]:
            print(f"WARNING: {record['run_id']}: {warning}", flush=True)
        self.settled[record["run_id"]] = record
        self.save()
        return record

    def save(self):
        """Copy the files of every run so far next to the paper's data, commit them, and push the branch."""
        folder = self.root / "experiments" / self.name
        runs = sorted({r["run_id"]: r for r in [*self.mine(), *self.settled.values()]}.items())
        for run_id, _ in runs:
            source = self.root / measure.OUTPUTS / run_id
            for path in filter(Path.is_file, source.iterdir() if source.is_dir() else []):
                copy = folder / run_id / path.name
                size = path.stat().st_size
                # A size that differs is a copy that a power loss cut short.
                if size <= MAX_COPY_BYTES and not (copy.is_file() and copy.stat().st_size == size):
                    copy.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(path, copy)
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / "runs.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["run_id", "step", "kind", "status", "seed", "target", "device", "started_at_utc", "elapsed_s",
                             *(f"{c}_j" for c in self.counters), "mean_power_w", "val_error", "passes", "notes"])
            writer.writerows(self.row(r) for _, r in runs)
        relative = folder.relative_to(self.root).as_posix()
        # Forced, because .gitignore leaves out model files; these are small.
        run_queue.git(self.root, "add", "-f", "--", relative)
        if run_queue.git(self.root, "diff", "--cached", "--name-only", "--", relative):
            run_queue.git(self.root, "commit", "-q", "-m", f"chore: save the files of {runs[-1][0]}", "--", relative)
            self.push()

    def push(self):
        """Push the branch; without a network the run goes on, and the next step tries again."""
        if not self.cfg["backup"]["push"]:
            return
        command = ["git", "-C", str(self.root), "push", "-q", "origin", "HEAD"]
        # No login window or prompt may hold up a run that nobody watches.
        env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}
        try:
            done = subprocess.run(command, env=env, capture_output=True, text=True, errors="replace", timeout=120)
            problem = done.stderr.strip() if done.returncode else None
        except subprocess.TimeoutExpired:
            problem = "no answer in 120 s"
        if problem:
            print(f"WARNING: the push failed, the data are only on this PC for now: {problem}", flush=True)

    def row(self, r):
        """One runs.csv row: what the run was, what it used and how it ended."""
        w, a = r["measurement"]["run"], r["accuracy"]
        joules = [(w["energy_j"] or {}).get(c) for c in self.counters]
        power_w = sum(joules) / w["elapsed_s"] if None not in joules and w["elapsed_s"] else None
        error = self.val_error(r) if r["training"]["history_path"] else None
        return [r["run_id"], Path(r["config_path"]).stem.removeprefix(f"{self.name}-"), r["run_kind"], r["status"],
                r["training_seed"], a["target_relative_l2"], r["device_placement"], r["started_at_utc"], w["elapsed_s"],
                *joules, power_w, error, a["passes"], r["failure_or_stop_reason"] or r["notes"]]

    def tables(self, kind, **tables):
        head = {"run": {"kind": kind}, "protocol": self.cfg["protocol"], "measure": self.cfg["measure"]}
        return {**head, **tables}

    def record_path(self, record):
        return (measure.RECORDS / f"{record['run_id']}.json").as_posix()

    def val_error(self, record):
        """Best validation error of a training record, or None when it diverged."""
        if record["status"] != "completed":
            return None
        return json.loads(artifact(self.root, record, "history.json"))["val_error"]

    def gate(self, name, target, references, **tables):
        """The accuracy gate of one setting, [pinn] with [model] or [classical], at one target."""
        [method] = {"classical", "pinn"} & set(tables)
        g = {**self.cfg["gate"], "method": method, "target": target, "references": references}
        del g["targets"], g["safety"]
        return self.step(f"gate-{name}", "gate", self.tables("gate", gate=g, **tables))

    def trial(self, name, target, method, verify, gate_record, seed, threads, k, active, rise_s=0.0, **tables):
        """One trial of k queries per block of a setting that passed gate_record."""
        trials = self.cfg["trials"]
        t = {key: trials[key] for key in ("blocks", "gap_s", "min_order", "verify_cases")} | {
            "method": method, "target": target, "threads": threads, "seed": seed, "queries_per_block": k,
            "rise_discard_s": rise_s, "active_counters": active, "verify_record": self.record_path(verify),
            "gate_record": self.record_path(gate_record),
        }
        # run_trials.py reads [classical] for every method.
        record = self.step(f"trial-{name}", "run_trials", self.tables("trial", trials=t, **{"classical": {}, **tables}))
        shortest = min(b["elapsed_s"] for b in record["measurement"]["query_blocks"])
        if shortest < trials["min_block_s"]:
            print(f"WARNING: {record['run_id']} has a block of {shortest:.2f} s, below {trials['min_block_s']} s")
        return record

    def open_group(self, prefix, size):
        """Name of the first trial group that is empty or whole; one that a stop cut in two is left behind."""
        number = 1
        while True:
            name = f"{prefix}-group-{number}-"
            if sum(r["status"] == "completed" for r in self.mine(f"trial-{name}")) in (0, size):
                return name
            number += 1


def need_gpu(devices):
    """Stop at once when a step needs the GPU and torch cannot use it, and not after the classical steps."""
    if "cuda" not in devices:
        return
    # In its own process, so this script holds no CUDA context while a step is measured.
    code = "import torch; print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')"
    name = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout.strip()
    if not name:
        sys.exit("the settings need a GPU, but torch cannot use one; install the CUDA build of torch (CONTRIBUTING.md)")
    print(f"PINN steps run on {name}", flush=True)


def need_gpu_limit(m):
    """Stop when the GPU board has another power limit than [measure] gpu_limit_w.

    The limit can go back to its default at a restart, and the run carries on by itself after a power cut. Without this
    check, two parts of one comparison could then run on a GPU with different limits.
    """
    nvml, handle = measure._open_gpu(m["gpu_index"])
    try:
        found = nvml.nvmlDeviceGetPowerManagementLimit(handle) / 1e3
    finally:
        nvml.nvmlShutdown()
    if abs(found - m["gpu_limit_w"]) > 1:
        sys.exit(f"the GPU limit is {found:.0f} W, but this run needs {m['gpu_limit_w']:.0f} W; set it as administrator "
                 f"with: nvidia-smi -pl {m['gpu_limit_w']:.0f}")


def run_study(s):
    cfg, root = s.cfg, s.root
    targets, trials, seeds = cfg["gate"]["targets"], cfg["trials"], cfg["seeds"]

    # The solver check counts only when it ran on the current solver code.
    solver = "src/pinn_energy_break_even/classical.py"
    since = run_queue.git(run_queue.CODE, "log", "-1", "--format=%H", "--", solver)
    verify = s.run({"script": "verify_classical", "config": cfg["sources"]["verify"], "seed": None, "since": since})

    keep = ("gate", "reference", "sweep", "classical")
    source = s.source("reference")
    references = s.step("reference", "make_reference", s.tables("reference", **{k: source[k] for k in keep if k in source}))
    refs_path = references["accuracy"]["reference_path"]
    source = s.source("sweep")
    source["sweep"].update(cfg.get("sweep", {}), references=refs_path)
    source["classical"].update(cfg.get("classical", {}))
    solver_defaults = source["classical"]
    sweep = s.step("sweep", "sweep_classical", s.tables("sweep", **{k: source[k] for k in keep if k in source}))
    sweep_path = sweep["accuracy"]["errors_path"]
    swept = json.loads(artifact(root, sweep, "sweep.json"))
    # The cheapest passing setting by energy and by runtime; one entry when both are the same.
    picks = {t: sorted(set(swept["chosen"][repr(t)].values()), key=str) for t in targets}
    if any(None in p for p in picks.values()):
        sys.exit(f"no classical setting passes every target on the validation set: {swept['chosen']}")

    recipes = {r["name"]: r for r in cfg["recipes"]}
    # Recorded only: training does not read the target.
    common = {"references_path": refs_path, "target_relative_l2": min(targets)}
    full = {
        name: {"pinn": {**cfg["pinn"], **r.get("pinn", {})}, "train": {**cfg["train"], **r.get("train", {}), **common}}
        for name, r in recipes.items()
    }

    # Costs of S_P that are known already: the W0 recipe check and the validation references.
    fixed = [json.loads((root / p).read_text(encoding="utf-8"))["measurement"]["run"] for p in cfg["sources"]["other_tuning"]]
    fixed.append(references["phases"]["val_references"])
    predict = {
        **cfg["predict"], "targets": targets, "counters": s.counters, "sweep_path": sweep_path,
        "references_path": refs_path, "fixed_j": sum(map(s.energy, fixed)), "fixed_s": sum(w["elapsed_s"] for w in fixed),
        "recipes": [{"name": name, **tables} for name, tables in full.items()],
    }
    predictions, query_s = [], {}
    # The training device first, because its run also holds the step costs that the others read.
    for place in sorted(trials["placements"], key=lambda d: d != cfg["pinn"]["device"]):
        if predictions:
            predict["probe_record"] = s.record_path(predictions[0])
        predictions.append(s.step(f"predict-{place}", "predict_break_even",
                                  s.tables("prediction", pinn={**cfg["pinn"], "device": place}, predict=predict)))
        costs = json.loads(artifact(root, predictions[-1], "prediction.json"))["unit_costs"]
        query_s.update({(name, place): c["s"]["query"] for name, c in costs.items()})

    attempts_s = {n: a["s"] for n, a in json.loads(artifact(root, predictions[0], "prediction.json"))["attempts"].items()}
    print(f"predicted time of the seed-0 search: {sum(attempts_s.values()) / 3600:.1f} h; minutes per recipe: "
          f"{ {n: round(t / 60, 1) for n, t in attempts_s.items()} }", flush=True)

    def train(name, recipe, kind, seed):
        return s.step(f"{name}-{recipe}", "train_pinn", s.tables(kind, **full[recipe]), seed)

    tuned = {}
    for name in recipes:
        record = train("tune", name, "tuning", seeds["search"])
        tuned[name] = (record, s.val_error(record))
    chosen = {
        t: pick_recipe(tuned, cfg["gate"]["safety"] * t, lambda r: s.energy(r["measurement"]["training"])) for t in targets
    }
    if None in chosen.values():
        sys.exit("every recipe of the seed-0 search diverged")
    print(f"picked recipes: {chosen}; validation errors: { {n: e for n, (_, e) in tuned.items()} }", flush=True)

    attempts = {
        name: [tuned[name][0], *(train("train", name, "training", seed) for seed in seeds["full"])]
        for name in dict.fromkeys(chosen.values())
    }

    n_heldout = cfg["params"]["n_heldout"]
    cpu = [c for c in s.counters if not c.startswith("gpu-")]
    gates = {}
    for t in targets:
        name = chosen[t]
        judged = {}
        pinn = full[name]["pinn"]
        for r in attempts[name]:
            if r["status"] == "completed":
                model = {"path": r["model_path"], "sha256": r["model_sha256"]}
                judged[r["run_id"]] = s.gate(f"pinn-{t}-seed-{r['training_seed']}", t, refs_path, pinn=pinn, model=model)
        deployed = min((r for r in attempts[name] if r["status"] == "completed"), key=s.val_error)
        classical = {}
        for i in picks[t]:
            setting = {k: v for k, v in swept["candidates"][i].items()
                       if k in ("n_cells", "method", "amg_reuse", "rtol") and v is not None}
            extra = {k: v for k, v in solver_defaults.items() if k != "threads"}
            classical[i] = (
                {**extra, **setting}, s.gate(f"classical-{t}-{i}", t, refs_path, classical={**extra, **setting}))
        gates[t] = (pinn, deployed, judged, classical)

    # A group runs back to back in mirrored order (classical, PINN, PINN, classical), so a slow drift of the PC adds the
    # same amount to both methods and cancels in the comparison.
    analyses = []
    for t, (pinn, deployed, judged, classical) in gates.items():
        verdict = judged[deployed["run_id"]]
        for i, (setting, classical_gate) in classical.items():
            k = block_size(swept["candidates"][i]["per_query"]["elapsed_s"], trials, n_heldout)
            rest = (t, "classical", verify, classical_gate)
            args = {"threads": solver_defaults["threads"], "k": k, "active": cpu, "classical": setting}
            both = passed(classical_gate) and passed(verdict)
            places = trials["placements"] if both else []
            group = s.open_group(f"{t}-{i}", 2 + 2 * len(places))
            model = {"path": deployed["model_path"], "sha256": deployed["model_sha256"]}

            def pinn_trial(place, half):
                on_gpu = place != "cpu"
                return s.trial(
                    f"{group}pinn-{place}-{half}", t, "pinn", verify, verdict, seed=half, threads=trials["pinn_threads"],
                    k=block_size(query_s[chosen[t], place], trials, n_heldout), active=s.counters if on_gpu else cpu,
                    rise_s=trials["gpu_rise_discard_s"] if on_gpu else 0.0, pinn={**pinn, "device": place}, model=model,
                )

            runs = []
            if passed(classical_gate):
                runs.append(s.trial(f"{group}classical-1", *rest, seed=1, **args))
                runs += [pinn_trial(place, 1) for place in places]
                runs += [pinn_trial(place, 2) for place in reversed(places)]
                runs.append(s.trial(f"{group}classical-2", *rest, seed=2, **args))
            # A target that the deployed seed missed is missed, whatever the other seeds did.
            pinn_gates = list(judged.values()) if passed(verdict) else [verdict]
            analyses.append((t, i, runs + pinn_gates + [classical_gate]))

    for t, i, recs in analyses:
        source = s.source("analyze")
        tried = attempts[chosen[t]]
        source["analysis"].update(
            records=[s.record_path(r) for r in [*(r for r, _ in tuned.values()), *tried[1:], *recs]],
            attempts=[s.record_path(r) for r in tried], other_tuning=cfg["sources"]["other_tuning"],
            val_references=s.record_path(references), recipe=chosen[t],
            predictions=[s.record_path(r) for r in predictions],
        )
        s.step(f"analyze-{t}-{i}", "analyze", {k: source[k] for k in ("run", "measure", "analysis")})


def main(run=run_study, doc=__doc__):
    """Run the steps of run(study) from the settings file; run_w1_rerun.py passes its own."""
    parser = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, required=True, help="settings file, configs/w1-run.toml")
    parser.add_argument("--root", type=Path, required=True, help="repository root; records and outputs are under it")
    args = parser.parse_args()
    if sys.platform == "win32":
        # ES_CONTINUOUS | ES_SYSTEM_REQUIRED: no sleep while this process lives.
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    root = args.root.resolve()
    study = Study(args.config.resolve(), root)
    with socket.socket() as only_one:
        try:
            only_one.bind(("127.0.0.1", PORT))
        except OSError:
            sys.exit("run_w1.py is already running on this PC")
        need_gpu({study.cfg["pinn"]["device"], *study.cfg["trials"]["placements"]})
        m = study.cfg["measure"]
        if "gpu_limit_w" in m:
            need_gpu_limit(m)
        with measure.reserved_gpu(m["gpu_index"]) if m.get("reserve_gpu") else contextlib.nullcontext("not asked") as refused:
            if m.get("reserve_gpu"):
                print("the GPU is reserved for one compute process until this run ends" if refused is None else
                      f"WARNING: the driver does not reserve the GPU ({refused}); close other programs", flush=True)
            run_queue.commit_left(root)
            # Also shows at once whether this PC can push.
            study.push()
            run(study)
            study.push()
    print("W1 run finished", flush=True)


if __name__ == "__main__":
    main()
