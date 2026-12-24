"""Run W1 again with both methods doing no more work than each target needs, and with both queries as fast as we can.

In the first run (configs/w1-run.toml) the solver answered from a coarse grid while the PINN computed every point of the
output grid G, every training ran its whole budget although the target was met long before, and a faster solver for this
kind of chip was left out. Here the rules are the same for both methods. They are in docs/research-plan.md Sec. 8, "W1
rerun". The records of the first run stay as they are; only the cost of its trainings is read.

Order: solver check, references, one sweep per classical variant, a prediction per target and device before any training, the
recipes of each target in order, seeds 1 and 2 of the recipe that is found, PINN query sweeps, gates, trials, analysis.
Steps, records, cap and restarts work as in run_w1.py.

The classical variants are the steps of a ladder, from a solver that is run without any care for cost to the fastest one
we know. They are swept, gated and measured apart, against the same networks, so the change of N* from step to step comes
from the solver alone. For each target and variant, the setting that was cheapest by
energy is compared in J and the one that was cheapest by runtime in s. Where both are the same setting there is one
analysis; [analysis] read_units says which unit to read.
"""

import json

import run_queue
import run_w1
from predict_break_even import artifact, cost

UNITS = {"by_energy": "J", "by_runtime": "s"}
# The keys of a [[variants]] table that replace a key of [sweep]; the others go to [classical].
SWEPT = ("n_cells", "methods", "amg_reuse", "rtol")


def model_of(record):
    return {"path": record["model_path"], "sha256": record["model_sha256"]}


def recipes_of(cfg, target, refs_path):
    """The recipes of a target in their order: name -> [pinn] and [train] tables, with the target's stop rule."""
    changes = {r["name"]: r for r in cfg["recipes"]}
    extra = {"stop_error": cfg["search"]["stop"] * target, "references_path": refs_path, "target_relative_l2": target}
    return {
        name: {"pinn": {**cfg["pinn"], **changes[name].get("pinn", {})},
               "train": {**cfg["train"], **changes[name].get("train", {}), **extra}}
        for name in cfg["search"]["order"][repr(target)]
    }


def predict(s, target, recipes, classical, references):
    """The short check of the paper at one target, made before any training: one record per device of the trials.

    An untrained network costs the same per query, and the grid of the solver's choice is the best case for the PINN,
    because it assumes that the network itself makes no error. Each prediction holds every classical variant, so the
    check is tested on "yes" and on "no" answers. The recipes are probed once, on the training device; the trials use the
    cheaper device, so the queries are timed on all of them.
    """
    cfg, val_refs = s.cfg, references["phases"]["val_references"]
    against, home = cfg["predict"]["variant"], cfg["pinn"]["device"]
    swept = classical[against][1]
    pick = swept["chosen"][repr(target)]["by_runtime"]
    if pick is None:
        raise SystemExit(f"target {target}: no {against} setting passes on the validation set")
    made = []
    for device in dict.fromkeys([home, *cfg["trials"]["placements"]]):
        query = {"device": device, "query_cells": swept["candidates"][pick]["n_cells"],
                 "query_fill": cfg["classical"]["fill"], "fill_on": "host" if device == "cpu" else "device"}
        # Away from the training device only queries are timed, so they get the thread count of the trials.
        other = {} if device == home else {
            "threads": cfg["pinn_sweep"]["threads"], "probe_record": s.record_path(made[0])}
        made.append(s.step(f"predict-{target}-{device}", "predict_break_even", s.tables(
            "prediction", pinn={**cfg["pinn"], "device": device}, predict={
                **{k: v for k, v in cfg["predict"].items() if k != "variant"}, "targets": [target],
                "counters": s.counters, "references_path": references["accuracy"]["reference_path"],
                "sweep_paths": {name: r["accuracy"]["errors_path"] for name, (r, *_) in classical.items()},
                "fixed_j": s.energy(val_refs), "fixed_s": val_refs["elapsed_s"],
                "recipes": [{"name": n, "pinn": {**r["pinn"], **query}, "train": r["train"]}
                            for n, r in recipes.items()],
                **other})))
    return made


def search(s, target, recipes):
    """Train seed 0 of each recipe until one is good enough, then the other seeds of it.

    Returns its name, the tuning records in order and the attempts. If no recipe is good enough, the one with the lowest
    validation error is used, and the gate decides.
    """
    rule, tried = s.cfg["search"], {}
    for name, tables in recipes.items():
        record = s.step(f"tune-{target}-{name}", "train_pinn", s.tables("tuning", **tables), rule["seed"])
        tried[name] = record, s.val_error(record)
        if tried[name][1] is not None and tried[name][1] <= rule["good"] * target:
            break
    finished = {name: error for name, (_, error) in tried.items() if error is not None}
    if not finished:
        raise SystemExit(f"target {target}: every recipe diverged")
    chosen = min(finished, key=finished.get)
    print(f"target {target}: recipe {chosen}; validation errors {finished}", flush=True)
    attempts = [tried[chosen][0], *(
        s.step(f"train-{target}-{chosen}", "train_pinn", s.tables("training", **recipes[chosen]), seed)
        for seed in rule["full"])]
    return chosen, [record for record, _ in tried.values()], attempts


def run_rerun(s):
    cfg = s.cfg
    targets, trials = cfg["gate"]["targets"], cfg["trials"]
    n_heldout, cpu = cfg["params"]["n_heldout"], [c for c in s.counters if not c.startswith("gpu-")]
    missing = [p for p in cfg["earlier"]["search"] if not (s.root / p).is_file()]
    if missing:
        raise SystemExit(f"the records of the first run must be on this branch (PR #81); missing: {', '.join(missing)}")

    solver = "src/pinn_energy_break_even/classical.py"
    since = run_queue.git(run_queue.CODE, "log", "-1", "--format=%H", "--", solver)
    verify = s.run({"script": "verify_classical", "config": cfg["sources"]["verify"], "seed": None, "since": since})

    source = s.source("reference")
    references = s.step("reference", "make_reference", s.tables(
        "reference", gate=source["gate"], reference=source["reference"], classical=cfg["reference_solver"]))
    refs_path = references["accuracy"]["reference_path"]

    # Classical: one sweep per variant; variant -> (sweep record, sweep.json, [classical] table).
    classical = {}
    for variant in cfg["variants"]:
        source = s.source("sweep")
        source["sweep"].update(cfg["sweep"], references=refs_path)
        source["sweep"].update({k: v for k, v in variant.items() if k in SWEPT})
        methods = source["sweep"]["methods"]
        # sweep_classical.py refuses a cap for a method that it does not run.
        source["sweep"]["max_cells"] = {k: v for k, v in source["sweep"].get("max_cells", {}).items() if k in methods}
        source["classical"].update(
            {**cfg["classical"], **{k: v for k, v in variant.items() if k not in (*SWEPT, "name")}})
        record = s.step(f"sweep-{variant['name']}", "sweep_classical",
                        s.tables("sweep", **{k: source[k] for k in ("gate", "sweep", "classical")}))
        classical[variant["name"]] = record, json.loads(artifact(s.root, record, "sweep.json")), source["classical"]

    recipes = {t: recipes_of(cfg, t, refs_path) for t in targets}
    predictions = {t: predict(s, t, recipes[t], classical, references) for t in targets}

    analyses = []
    trained = {t: search(s, t, recipes[t]) for t in targets}
    for t in targets:
        chosen, tuning, attempts = trained[t]
        finished = [r for r in attempts if r["status"] == "completed"]
        deployed, network = min(finished, key=s.val_error), recipes[t][chosen]["pinn"]

        # One sweep per target and device: each target pays for its own, and a process that opened CUDA raises the idle
        # power of the board.
        swept_pinn = {}
        for device in trials["placements"]:
            table = {**cfg["pinn_sweep"], "device": device, "references": refs_path, "energy_counters": s.counters,
                     "fill_on": ["host"] if device == "cpu" else ["host", "device"],
                     "models": [{"target": t, "pinn": network, **model_of(deployed)}]}
            gate = {k: cfg["gate"][k] for k in ("rule", "quantile")}
            record = s.step(f"sweep-pinn-{t}-{device}", "sweep_pinn", s.tables("sweep", gate=gate, sweep=table))
            swept_pinn[device] = record, json.loads(artifact(s.root, record, "sweep.json"))

        def pinn_pick(by):
            """(device, index) of the cheapest passing PINN setting over all devices, or None when none passes."""
            found = [(device, swept["chosen"][repr(t)][by]) for device, (_, swept) in swept_pinn.items()]
            return min((p for p in found if p[1] is not None), default=None, key=lambda p: cost(
                swept_pinn[p[0]][1]["candidates"][p[1]]["per_query"], UNITS[by], s.counters))

        # (variant, classical index, PINN pick) -> the units to read from its analysis.
        pairs = {}
        for name, (_, swept, _) in classical.items():
            for by, unit in UNITS.items():
                pair = name, swept["chosen"][repr(t)][by], pinn_pick(by)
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
                candidate = swept_pinn[device][1]["candidates"][j]
                setting = {**network, "device": device,
                           **{k: candidate[k] for k in ("query_cells", "query_fill", "fill_on")}}
                pinn_gates[pick] = {
                    r["run_id"]: s.gate(f"pinn-{t}-{device}-{j}-seed-{r['training_seed']}", t, refs_path, pinn=setting,
                                        model=model_of(r)) for r in finished}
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

        runs = {r["run_id"]: r for r in [*tuning, *attempts]}
        for (name, i, pick), units in pairs.items():
            judged = pinn_gates[pick]
            # A target that the deployed seed missed is missed, whatever the other seeds did.
            own = list(judged.values()) if pick in done else [judged[deployed["run_id"]]]
            recs = [*runs.values(), *done.get((name, i), []), *(done.get(pick, []) if (name, i) in done else []),
                    *own, classical_gates[name, i]]
            analyses.append((f"{t}-{name}-{i}-{pick[0]}-{pick[1]}", units, dict(
                records=[s.record_path(r) for r in recs], attempts=[s.record_path(r) for r in attempts],
                val_references=s.record_path(references), earlier_search=cfg["earlier"]["search"], read_units=units,
                setup_sweeps={"pinn": [s.record_path(r) for r, _ in swept_pinn.values()],
                              "classical": [s.record_path(classical[name][0])]},
                recipe=chosen, solver=name, predictions=[s.record_path(r) for r in predictions[t]])))

    for label, units, keys in analyses:
        source = s.source("analyze")
        source["analysis"].update(keys)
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
    run_w1.main(run_rerun, __doc__)
