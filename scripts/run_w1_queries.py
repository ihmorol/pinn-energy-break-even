"""Measure the W1 queries again with both methods as fast as we can make them, on the trainings of the first W1 run.

In the first run (configs/w1-run.toml) the classical solver answered from a coarse grid and filled in the output grid G,
while the PINN was evaluated at every point of G. Here both may use any grid that meets the target, with the same fill,
the same margin and one CPU thread. Nothing is trained: the models, the references, the recipe and the seed of each
target are those of the first run, and its records stay as they are.

Order: solver check, one sweep per classical variant, one PINN sweep per device, gates, trials, analysis. The rules are in
docs/research-plan.md Sec. 8, "W1 query rerun". Steps, records, cap and restarts work as in run_w1.py.

The classical variants are swept, gated and measured apart: a solver that starts from the closed-form mean, and one that
also stores a single solution at setup. The second shows how much of a W1 query one stored solution can answer.

For each target and variant, the setting that was cheapest by energy is compared in J and the one that was cheapest by
runtime in s. Where both are the same setting there is one analysis; [analysis] read_units says which unit to read.
"""

import json
import tomllib

import run_queue
import run_w1
from predict_break_even import artifact, cost

UNITS = {"by_energy": "J", "by_runtime": "s"}


def first_run(s, target):
    """What the first run decided for a target: its [analysis] table, the trained attempts and the deployed one."""
    first = run_w1.Study(s.root / s.cfg["first_run"]["settings"], s.root)
    paths = sorted((s.root / "configs").glob(f"{first.name}-analyze-{target}-*.toml"))
    if not paths:
        raise SystemExit(f"the first run has no analysis at {target}: its records must be on this branch (PR #81)")
    table = tomllib.loads(paths[0].read_text(encoding="utf-8"))["analysis"]
    attempts = [read(s, p) for p in table["attempts"]]
    finished = [r for r in attempts if r["status"] == "completed"]
    return table, finished, min(finished, key=first.val_error)


def read(s, path):
    return json.loads((s.root / path).read_text(encoding="utf-8"))


def model_of(record):
    return {"path": record["model_path"], "sha256": record["model_sha256"]}


def run_queries(s):
    cfg = s.cfg
    targets, trials = cfg["gate"]["targets"], cfg["trials"]
    n_heldout, cpu = cfg["params"]["n_heldout"], [c for c in s.counters if not c.startswith("gpu-")]
    first = {t: first_run(s, t) for t in targets}
    references = {table["val_references"] for table, _, _ in first.values()}
    [refs_path] = {read(s, p)["accuracy"]["reference_path"] for p in references}
    trained = {
        t: tomllib.loads((s.root / deployed["config_path"]).read_text(encoding="utf-8"))["pinn"]
        for t, (_, _, deployed) in first.items()
    }

    solver = "src/pinn_energy_break_even/classical.py"
    since = run_queue.git(run_queue.CODE, "log", "-1", "--format=%H", "--", solver)
    verify = s.run({"script": "verify_classical", "config": cfg["sources"]["verify"], "seed": None, "since": since})

    # Classical: one sweep per variant; variant -> (sweep record, sweep.json, [classical] table).
    classical = {}
    for variant in cfg["variants"]:
        source = s.source("sweep")
        source["sweep"].update(cfg["sweep"], references=refs_path)
        source["classical"].update(cfg["classical"], start=variant["start"])
        record = s.step(f"sweep-{variant['name']}", "sweep_classical",
                        s.tables("sweep", **{k: source[k] for k in ("gate", "sweep", "classical")}))
        classical[variant["name"]] = record, json.loads(artifact(s.root, record, "sweep.json")), source["classical"]

    # PINN: one sweep per device, because a process that opened CUDA raises the idle power of the board.
    pinn_sweeps = {}
    for device in trials["placements"]:
        table = {**cfg["pinn_sweep"], "device": device, "references": refs_path, "energy_counters": s.counters,
                 "fill_on": ["host"] if device == "cpu" else ["host", "device"],
                 "models": [{"target": t, "pinn": trained[t], **model_of(first[t][2])} for t in targets]}
        gate = {k: cfg["gate"][k] for k in ("rule", "quantile")}
        record = s.step(f"sweep-pinn-{device}", "sweep_pinn", s.tables("sweep", gate=gate, sweep=table))
        pinn_sweeps[device] = record, json.loads(artifact(s.root, record, "sweep.json"))

    def pinn_pick(target, by):
        """(device, index) of the cheapest passing PINN setting over all devices, or None when none passes."""
        found = [(device, swept["chosen"][repr(target)][by]) for device, (_, swept) in pinn_sweeps.items()]
        found = [(device, i) for device, i in found if i is not None]
        return min(found, default=None, key=lambda pick: cost(
            pinn_sweeps[pick[0]][1]["candidates"][pick[1]]["per_query"], UNITS[by], s.counters))

    analyses = []
    for t in targets:
        table, attempts, deployed = first[t]
        # (variant, classical index, PINN pick) -> the units to read from its analysis.
        pairs = {}
        for name, (_, swept, _) in classical.items():
            for by, unit in UNITS.items():
                pair = name, swept["chosen"][repr(t)][by], pinn_pick(t, by)
                if None in pair:
                    print(f"WARNING: target {t}, {name}, {unit}: no setting of one method passed the validation set")
                else:
                    pairs.setdefault(pair, []).append(unit)

        # Every setting is gated on the held-out set. All attempts are gated for each PINN setting, for the pass rate.
        pinn_gates, classical_gates, settings = {}, {}, []
        for name, i, pick in pairs:
            if (name, i) not in classical_gates:
                candidate, base = classical[name][1]["candidates"][i], classical[name][2]
                setting = {k: v for k, v in base.items() if k != "threads"} | {
                    k: candidate[k] for k in ("n_cells", "method", "amg_reuse", "rtol") if candidate[k] is not None}
                classical_gates[name, i] = s.gate(f"{name}-{t}-{i}", t, refs_path, classical=setting)
                settings.append((
                    (name, i), f"{name}-{i}", "classical", classical_gates[name, i],
                    {"threads": base["threads"], "active": cpu, "classical": setting,
                     "k": run_w1.block_size(candidate["per_query"]["elapsed_s"], trials, n_heldout)}))
            if pick not in pinn_gates:
                device, j = pick
                candidate = pinn_sweeps[device][1]["candidates"][j]
                setting = {**trained[t], "device": device,
                           **{k: candidate[k] for k in ("query_cells", "query_fill", "fill_on")}}
                pinn_gates[pick] = {
                    r["run_id"]: s.gate(f"pinn-{t}-{device}-{j}-seed-{r['training_seed']}", t, refs_path, pinn=setting,
                                        model=model_of(r)) for r in attempts}
                on_gpu = device != "cpu"
                settings.append((
                    pick, f"pinn-{device}-{j}", "pinn", pinn_gates[pick][deployed["run_id"]],
                    {"threads": cfg["pinn_sweep"]["threads"], "active": s.counters if on_gpu else cpu, "pinn": setting,
                     "model": model_of(deployed), "rise_s": trials["gpu_rise_discard_s"] if on_gpu else 0.0,
                     "k": run_w1.block_size(candidate["per_query"]["elapsed_s"], trials, n_heldout)}))

        # All settings of a target run in one group, there and back, so a slow drift of the PC adds the same to each.
        settings = [x for x in settings if run_w1.passed(x[3])]
        group = s.open_group(str(t), 2 * len(settings))
        done = {key: [] for key, *_ in settings}
        for half, order in ((1, settings), (2, settings[::-1])):
            for key, label, method, gate, args in order:
                done[key].append(s.trial(f"{group}{label}-{half}", t, method, verify, gate, seed=half, **args))

        searched = [p for p in table["records"] if read(s, p)["run_kind"] in ("tuning", "training")]
        for (name, i, pick), units in pairs.items():
            judged = pinn_gates[pick]
            own = [judged[deployed["run_id"]]] if pick not in done else list(judged.values())
            analyses.append((f"{t}-{name}-{i}-{pick[0]}-{pick[1]}", table, searched, name, units,
                             [*done.get((name, i), []), *(done.get(pick, []) if (name, i) in done else []),
                              *own, classical_gates[name, i]]))

    for label, table, searched, name, units, recs in analyses:
        source = s.source("analyze")
        sweeps = {"pinn": [r for r, _ in pinn_sweeps.values()], "classical": [classical[name][0]]}
        used = [read(s, p) for p in (*searched, table["val_references"])] + recs + sum(sweeps.values(), [])
        source["analysis"].update(
            {k: table[k] for k in ("attempts", "other_tuning", "val_references")},
            records=[*searched, *map(s.record_path, recs)],
            setup_sweeps={m: [s.record_path(r) for r in rs] for m, rs in sweeps.items()},
            protocol_commits=sorted({r["protocol"]["commit"] for r in used}), read_units=units,
        )
        record = s.step(f"analyze-{label}", "analyze", {k: source[k] for k in ("run", "measure", "analysis")})
        for cell in json.loads(artifact(s.root, record, "analysis.json"))["cells"]:
            readings = [(unit, cell.get(unit, {})) for unit in units]
            if "J" in units:
                # Energy has two rows: the devices that each method uses, and the whole boundary for both.
                readings.append(("J, our own devices", cell.get("active_devices", {}).get("J", {})))
            for unit, result in readings:
                print(f"{label} in {unit}: {cell.get('gate_missed') or result.get('outcome', 'drift, no outcome')}, "
                      f"N* {result.get('n_star')} [{result.get('lo')}, {result.get('hi')}]", flush=True)


if __name__ == "__main__":
    run_w1.main(run_queries, __doc__)
