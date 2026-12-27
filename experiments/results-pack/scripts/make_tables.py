"""CSV tables of every W0 and W1 result, read from the committed run records. No measured number is typed here.

Run from the repository root (standard library only):
  python experiments/results-pack/scripts/make_tables.py

The only typed results are the W0 validation errors in W0_TRAININGS. The W0 records do not hold them, so they come from
docs/research-plan.md Sec. 8 and docs/figures/visual-guide/data.mjs, rounded as they are there.
"""

import csv
import json
import statistics
import tomllib
from pathlib import Path

PACK = Path(__file__).resolve().parents[1]
ROOT = PACK.parents[1]
EXP = ROOT / "experiments"
CPU, GPU = "package-0", "gpu-0"
STEPS = {"fine": "1 Fine grid", "matched": "2 Matched", "solver": "3 Reuse", "stored": "4 Stored map",
         "transform": "5 Direct"}
ANSWERS = {
    "crossing_measured": "Break-even point, inside the measured number of queries",
    "crossing_extrapolated": "Break-even point, beyond the measured number of queries",
    "indistinguishable": "Cannot tell: the two query costs are too close",
    "no_crossing": "No break-even point: a PINN query costs more",
    "cheaper_from_start": "PINN is cheaper from the first query",
    "cheaper_at_first": "PINN is cheaper at first, the solver is cheaper later",
    "not_quoted_drift": "Not quoted: the measurement drifted above the limit",
    "crossing": "Break-even point", "too_close": "Too close to call",
}
W0_TRAININGS = {
    "20261209T172101Z": ("base recipe", 0.129), "20261209T172203Z": ("Adam only", None),
    "20261209T172233Z": ("width 64", None), "20261209T172409Z": ("4000 points", 0.099),
    "20261209T172520Z": ("L-BFGS 8000 points", None), "20261209T174529Z": ("Adam 10k, L-BFGS 10k", 0.152),
    "20261209T175004Z": ("Adam 30k, L-BFGS 10k", 0.132), "20261209T180508Z": ("weight 100", 0.043),
    "20261209T180611Z": ("weight 1000", 0.020), "20261209T180712Z": ("weight 10000", 0.021),
    "20261209T182141Z": ("weight 1000, 4000 points", None), "20261209T182252Z": ("weight 1000, width 64", None),
    "20261209T182427Z": ("picked recipe", 0.0135), "20261209T183659Z": ("picked recipe", 0.0233),
    "20261209T183854Z": ("picked recipe", 0.0192), "20261212T142025Z": ("split network, width 64", 0.00134),
    "20261212T142236Z": ("split network, width 32", 0.00207),
}

records = {p.stem: json.loads(p.read_text()) for p in sorted((EXP / "records").glob("*.json"))}
steps = {}
for name in ("w1-run", "w1-rerun"):
    with open(EXP / name / "runs.csv", newline="") as f:
        steps |= {row["run_id"]: row["step"] for row in csv.DictReader(f)}


def campaign(run_id):
    return {"20261209": "W0 pilot", "20261212": "W1 estimate", "20261223": "W1 first run", "20261224": "W1 rerun"}[run_id[:8]]


def raw(run_id, name):
    path = EXP / ("w1-run" if campaign(run_id) == "W1 first run" else "w1-rerun") / run_id / name
    return json.loads(path.read_text()) if path.exists() else None


def of_kind(kind, *campaigns):
    return [r for i, r in records.items() if r["run_kind"] in kind and (not campaigns or campaign(i) in campaigns)]


def joules(window, *counters):
    energy = window["energy_j"] or {}
    values = [energy.get(c) for c in counters or (CPU, GPU)]
    return None if None in values else sum(values)


def config(record):
    return tomllib.loads((ROOT / record["config_path"]).read_text())


def solver_step(run_id):
    """Ladder step in a rerun step name such as gate-stored-0.01-7 or trial-0.01-group-1-stored-7-2."""
    return next((s for s in STEPS if f"-{s}-" in steps.get(run_id, "")), None)


def ratio(a, b):
    return a / b if a is not None and b else None


def cells(c):
    return "x".join(map(str, c))


COLUMNS = {}


def document(text):
    for line in text.strip().splitlines():
        name, unit, meaning = (part.strip() for part in line.split("|"))
        COLUMNS[name] = (unit, meaning)


document("""
run_id | - | ID of the run; the record is experiments/records/<run_id>.json
campaign | - | W0 pilot, W1 estimate, W1 first run or W1 rerun
workload | - | W0 is the simple chip with a known exact answer, W1 is the 3D chip with three layers and ten heat sources
step | - | Name of the step in the run script
run_kind | - | What the run was for
status | - | completed, failed or stopped
started_at_utc | UTC | Start time
ended_at_utc | UTC | End time
target | - | Largest allowed relative L2 error (0.01 is 1%, 0.001 is 0.1%)
method | - | pinn or classical
solver_step | - | One of the five ways to run the classical solver, from the weakest (1) to the strongest (5)
measure | - | energy_both_devices counts CPU package and GPU board for both methods; energy_own_devices leaves out the idle GPU for a method on the CPU; time is wall time
unit | - | Unit of every cost in the row: J or s
cost_reading | - | Which costs are counted in S_P and S_C (see table 02 in the README)
solver_setting | - | Grid and method that the solver used
pinn_setting | - | Grid, fill and device that the PINN query used
solver_cost_per_query | see unit | e_C, mean of all counted blocks
pinn_cost_per_query | see unit | e_P, mean of all counted blocks
pinn_over_solver_per_query | - | e_P / e_C; above 1 means a PINN query costs more
pinn_setup_cost | see unit | S_P: search, training attempts over the pass rate, validation references
solver_setup_cost | see unit | S_C
pass_rate | - | Share of the trained seeds that passed the accuracy gate
break_even_queries | queries | N* = (S_P - S_C) / (e_C - e_P); blank when there is none
break_even_low | queries | Lower end of the bootstrap interval
break_even_high | queries | Upper end of the bootstrap interval; blank when there is none
outcome | - | Outcome class from analysis.json
plain_answer | - | The outcome in plain words
queries_measured | queries | Largest number of queries that both methods really ran in one trial
largest_drift | per block | Largest drift of a trial; the limit is 0.01
recipe | - | Name of the PINN recipe
seed | - | Training seed
role | - | search (seed 0 of a recipe), attempt (a seed that is judged), or check
loss_type | - | energy (minimum of the field energy) or residual (weighted equation residuals)
network | - | single network or one network per layer
width | - | Neurons per hidden layer
depth | - | Hidden layers
cosines | - | Cosine inputs per side direction
precision | - | Number format in training
adam_steps_planned | steps | Adam steps allowed by the recipe
adam_steps_done | steps | Last Adam step at which the error was checked
lbfgs_iterations | iterations | L-BFGS iterations allowed
device | - | cpu or cuda (GPU)
time_s | s | Wall time of the metered window
cpu_energy_j | J | CPU package energy
gpu_energy_j | J | GPU board energy
total_energy_j | J | CPU package plus GPU board
mean_power_w | W | total_energy_j / time_s
energy_per_adam_step_j | J | Energy of the Adam phase, with its validation checks, over the Adam steps done
time_per_adam_step_ms | ms | Time of the Adam phase, with its validation checks, over the Adam steps done
best_val_error | - | Lowest worst-pair validation error of all checks
best_at_step | steps | Step of that check
kept_val_error | - | Validation error of the model that was kept
stop_reason | - | budget_done (all steps used) or target_met (stopped early)
gate_1pct | - | Held-out gate at 1%
gate_0.1pct | - | Held-out gate at 0.1%
value_source | - | Where a number comes from, when it is not the run record
phase | - | adam or lbfgs
global_step | steps | Adam step, plus the L-BFGS iteration in the second phase
loss | - | Training loss; the energy loss can be negative and its minimum is not zero
largest_gradient | - | Largest absolute gradient of a weight
val_error_worst | - | Worst relative L2 error of the 12 validation pairs
val_error_mean | - | Mean relative L2 error of the 12 validation pairs
val_error_best_pair | - | Smallest relative L2 error of the 12 validation pairs
elapsed_s | s | Time since the training started
energy_so_far_j | J | CPU package plus GPU board since the training started
error_level | - | Worst validation error that has to be reached
first_step | steps | First check at or below the level; blank when it was never reached
first_time_s | s | Time at that check
first_energy_j | J | Energy at that check
share_of_training_energy | - | first_energy_j over the energy of the entire training
pair | - | Number of the cooling pair (0 to 19 held-out, 0 to 11 validation); held-out pairs 0 to 3 are the corners
h_top | W/(m2 K) | Cooling of the top face
h_bottom | W/(m2 K) | Cooling of the bottom face
error | - | Relative L2 error on the output grid against the reference
meets_target | - | True when the error is at or below the target
worst_error | - | Largest error of the set; it decides the gate
second_largest_error | - | Second-largest error of the set
mean_error | - | Mean error of the set
margin | - | target / worst_error; above 1 passes
passes | - | Result of the gate or of the validation rule
candidate | - | Index of the setting in the sweep
linear_solver | - | lu, cg_amg, cg_ilu, cg_lu or transform
amg_reuse | - | fixed (built once) or per_query
rtol | - | Relative tolerance of CG
grid | cells | Cells in x, y and z
n_cells | cells | Number of cells
passes_1pct | - | Good enough at 1% on the validation set
passes_0.1pct | - | Good enough at 0.1% on the validation set
chosen_for | - | Targets for which this setting was the cheapest one that passed
failure | - | Error text when a setting failed
setup_s | s | Setup time of the setting
setup_j | J | Setup energy, CPU package plus GPU board
query_ms | ms | Time per query
query_mj | mJ | Energy per query, CPU package plus GPU board
mean_iterations | iterations | Mean CG iterations per query
fill | - | How the answer goes from the cells to the output grid
fill_on | - | host (CPU) or device
block | - | Number of the block in the trial
trial | - | 1 or 2; the second one runs in mirrored order
queries | queries | Counted queries
query_cpu_mj | mJ | CPU package energy per query
query_gpu_mj | mJ | GPU board energy per query
query_own_mj | mJ | Energy per query of the devices that the method uses
power_w | W | CPU package plus GPU board power in the block
sd_query_ms | ms | Standard deviation between blocks
sd_query_mj | mJ | Standard deviation between blocks
cv_query_mj | % | sd_query_mj over the mean
median_ms | ms | Median time of a single query
p95_ms | ms | 95th percentile of a single query
p99_ms | ms | 99th percentile of a single query
max_ms | ms | Slowest single query
part | - | Part of S_P
energy_j | J | CPU package plus GPU board
share | % | Share of the total
predicted_answer | - | Answer of the quick check before any training
measured_answer | - | Answer of the measurement
same_yes_or_no | - | True when both agree that there is or is not a break-even point; blank when one of them cannot tell
predicted_queries | queries | Predicted N* at pass rate 1
measured_queries | queries | Measured N*
predicted_over_measured | - | Ratio of the two
right_by_full_rule | - | Same answer and within a factor of 2; the rule was fixed before the run
predicted_over_measured_setup | - | Same ratio for S_P
predicted_over_measured_pinn_query | - | Same ratio for e_P
predicted_over_measured_solver_query | - | Same ratio for e_C
notes | - | Note of the record
activity | - | Group of runs
runs | - | Number of runs
time_h | h | Sum of run times
total_kj | kJ | CPU package plus GPU board
total_kwh | kWh | The same in kWh
runs_without_gpu_counter | - | Runs of the group with no GPU reading; their energy is the CPU package only
runs_without_energy | - | Runs of the group that made no energy claim
case | - | Verification case
level | - | Refinement level
order | - | Observed order between this level and the one before; 2 is expected
set | - | validation or held-out
error_estimate | - | Estimated error of the reference
observed_order | - | Observed order of the reference refinement
item | - | Name of the setting
value | - | Its value
queries_asked | queries | Number of queries
solver_total | see unit | S_C + queries x e_C
pinn_total | see unit | S_P + queries x e_P
cheaper | - | The method with the lower total; it uses the mean costs, so it can name a winner where the measurement cannot tell
inside_measured_range | - | False when the row is an extrapolation of the straight line
measured_solver_gain | x | Cost of step 1 over the cost of this step
table | - | File name
error_quarter_2 | - | Median worst validation error over the second quarter of the steps
error_quarter_3 | - | The same over the third quarter
error_quarter_4 | - | The same over the last quarter
change_last_quarter | % | error_quarter_4 against error_quarter_3; negative means the error still fell
lowest_error_quarter_4 | - | Lowest worst validation error in the last quarter
highest_error_quarter_4 | - | Highest worst validation error in the last quarter
loss_quarter_3 | - | Median loss at the checks of the third quarter
loss_quarter_4 | - | Median loss at the checks of the last quarter
steps_run | steps | Steps that the training did
convergence | - | Our reading by a fixed rule: above 5% error is not usable; a change of at most 15% in the last quarter is levelled off
""")
index = []


def write(name, about, rows):
    fields = list(rows[0])
    missing = [c for c in fields if c not in COLUMNS]
    if missing or any(list(r) != fields for r in rows):
        raise ValueError(f"{name}: undocumented columns {missing} or uneven rows")

    def text(v):
        return "" if v is None else f"{v:.6g}" if isinstance(v, float) else v

    with open(PACK / "tables" / f"{name}.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(fields)
        out.writerows([[text(v) for v in r.values()] for r in rows])
    index.append((name, about, fields, len(rows)))


# ---------------------------------------------------------------- break-even
def setting(record):
    s = record["measurement"] and config(record)
    if record["method"] == "pinn":
        p = s["pinn"]
        grid = f"{cells(p['query_cells'])}, {p['query_fill']}" if "query_cells" in p else "every point of the output grid"
        return f"{grid}, {p['device']}"
    c = s["classical"]
    text = f"{cells(c['n_cells'])}, {c['method']}"
    if c["method"] == "cg_amg":
        text += f" {c['amg_reuse']}"
    return text if c["method"] in ("lu", "transform") else f"{text}, rtol {c['rtol']:g}"


def readings(cell):
    """Every reading of one analysis cell: (cost reading, measure, unit, result)."""
    names = {"headline": cell, "without_validation_references": cell["without_val_references"]}
    names |= {k: cell[k] for k in ("with_sweeps", "with_earlier_search", "attempts_only") if k in cell}
    for reading, c in names.items():
        yield reading, "energy_both_devices", "J", c["J"]
        yield reading, "time", "s", c["s"]
    if "active_devices" in cell:
        yield "headline", "energy_own_devices", "J", cell["active_devices"]["J"]


def break_even_row(run_id, target, reading, measure, unit, c):
    used = [records[i] for i in raw(run_id, "analysis.json")["records"]]
    trial = {m: next(r for r in used if r["run_kind"] == "trial" and r["method"] == m) for m in ("classical", "pinn")}
    outcome = c.get("outcome", "not_quoted_drift")
    return {
        "campaign": campaign(run_id), "target": target,
        "solver_step": STEPS.get(solver_step(trial["classical"]["run_id"]), "First-run solver"),
        "cost_reading": reading, "measure": measure, "unit": unit,
        "solver_cost_per_query": c["e_c"], "pinn_cost_per_query": c["e_p"],
        "pinn_over_solver_per_query": c["e_p"] / c["e_c"], "pinn_setup_cost": c["s_p"], "solver_setup_cost": c["s_c"],
        "pass_rate": c["p_pass"],
        # The point value of an outcome that cannot be told apart from "none" is not a result.
        "break_even_queries": c.get("n_star") if outcome != "indistinguishable" else None,
        "break_even_low": c.get("lo") if outcome != "indistinguishable" else None,
        "break_even_high": c.get("hi") if outcome != "indistinguishable" else None,
        "outcome": outcome, "plain_answer": ANSWERS[outcome], "queries_measured": c.get("n_measured_max"),
        "largest_drift": max(c["drift"].values(), key=abs),
        "solver_setting": setting(trial["classical"]), "pinn_setting": setting(trial["pinn"]), "run_id": run_id,
    }


every, predictions = [], []
for r in of_kind(["analysis"]):
    run_id = r["run_id"]
    [cell] = raw(run_id, "analysis.json")["cells"]
    for reading, measure, unit, c in readings(cell):
        # At 1% the stored step has two settings: number 7 is the cheapest in energy, number 5 in time.
        if "stored-5-" in steps[run_id] and unit == "J" or "stored-7-" in steps[run_id] and unit == "s":
            continue
        every.append(break_even_row(run_id, cell["target"], reading, measure, unit, c))
    for unit, measure in (("J", "energy_both_devices"), ("s", "time")):
        if "stored-5-" in steps[run_id] and unit == "J" or "stored-7-" in steps[run_id] and unit == "s":
            continue
        p, m = cell["prediction_check"][unit], cell[unit]
        row = break_even_row(run_id, cell["target"], "headline", measure, unit, m)
        yes = {"crossing": True, "crossing_measured": True, "crossing_extrapolated": True, "no_crossing": False}
        both = [yes.get(p["predicted_outcome"]), yes.get(row["outcome"])]
        predictions.append({
            "campaign": row["campaign"], "target": row["target"], "solver_step": row["solver_step"], "measure": measure,
            "predicted_answer": ANSWERS[p["predicted_outcome"]], "measured_answer": row["plain_answer"],
            "same_yes_or_no": None if None in both else both[0] == both[1],
            "predicted_queries": p["predicted_n_star"][0], "measured_queries": row["break_even_queries"],
            "predicted_over_measured": p["ratio"], "right_by_full_rule": p["correct"],
            "predicted_over_measured_setup": p["parts"]["s_p"],
            "predicted_over_measured_pinn_query": p["parts"]["e_p"],
            "predicted_over_measured_solver_query": p["parts"]["e_c"], "run_id": run_id,
        })
order = {"energy_both_devices": 0, "energy_own_devices": 1, "time": 2}
every.sort(key=lambda r: (r["campaign"], -r["target"], order[r["measure"]], r["solver_step"]))
headline = [r for r in every if r["campaign"] == "W1 rerun" and r["cost_reading"] == "headline"]
write("01-break-even-headline", "The main result: is there a break-even point against each of the five solver steps?", headline)
write("02-break-even-all-cost-readings", "The same result with other choices of what counts as setup cost, and the first run", every)

ladder = []
for r in headline:
    base = next(b for b in headline if (b["target"], b["measure"], b["solver_step"]) == (r["target"], r["measure"], "1 Fine grid"))
    ladder.append({k: r[k] for k in ("target", "measure", "unit", "solver_step", "solver_setting", "solver_cost_per_query",
                                     "pinn_cost_per_query", "pinn_over_solver_per_query")}
                  | {"measured_solver_gain": base["solver_cost_per_query"] / r["solver_cost_per_query"]})
write("03-solver-ladder", "Cost of one query at each solver step, beside the same PINN", ladder)

totals = []
for r in headline:
    for n in (1, 10, 100, 1000, 10_000, 100_000, 1_000_000, 10_000_000):
        s = r["solver_setup_cost"] + n * r["solver_cost_per_query"]
        p = r["pinn_setup_cost"] + n * r["pinn_cost_per_query"]
        totals.append({"target": r["target"], "measure": r["measure"], "unit": r["unit"], "solver_step": r["solver_step"],
                       "queries_asked": n, "solver_total": s, "pinn_total": p, "cheaper": "pinn" if p < s else "classical",
                       "inside_measured_range": n <= r["queries_measured"]})
write("04-total-cost-at-query-counts", "Total cost of both methods for 1 to 10 million queries (our arithmetic from table 01)", totals)

# ---------------------------------------------------------------- training
gates = of_kind(["gate"])


def gate_result(model_sha, target):
    found = {r["accuracy"]["passes"] for r in gates if r["model_sha256"] == model_sha
             and r["accuracy"]["target_relative_l2"] == target}
    return {None: "not judged", True: "passed", False: "missed"}[found.pop() if found else None]


def checks(run_id):
    """Validation checks with one running step number: the L-BFGS phase goes on after the Adam steps."""
    adam = config(records[run_id])["train"]["adam_steps"]
    out, last = [], 0
    for c in raw(run_id, "checks.json"):
        last = c["step"] if c["phase"] == "adam" else last
        # The check at L-BFGS step 0 looks at the model after the last Adam step; an early stop ends there too.
        done = adam if records[run_id]["training"]["stop_reason"] == "budget_done" else last
        out.append({**c, "at": c["step"] if c["phase"] == "adam" else done + c["step"]})
    return out


trainings, curve, pairs, milestones = [], [], [], []
for r in of_kind(["training", "tuning"]):
    run_id, cfg, m = r["run_id"], config(r), r["measurement"]
    p, t, stamp = cfg["pinn"], cfg["train"], run_id[:16]
    has_checks = campaign(run_id) in ("W1 first run", "W1 rerun")
    if has_checks:
        c = checks(run_id)
        best = min(c, key=lambda e: e["val_error"])
        keep_best = t.get("keep_best", False)
        recipe, error, at = steps[run_id].split("-")[-1], best["val_error"], best["at"]
        kept, done, source = best["val_error"] if keep_best else c[-1]["val_error"], max(e["at"] for e in c if e["phase"] == "adam"), None
        # The last Adam check comes before the last step when every step was used.
        done = t["adam_steps"] if r["training"]["stop_reason"] == "budget_done" else done
    elif stamp in W0_TRAININGS:
        (recipe, kept), at, done, source = W0_TRAININGS[stamp], None, t["adam_steps"], "research plan Sec. 8"
        error, source = kept, source if kept else "validation error not in the repository"
    else:
        recipe = f"step-cost check, {Path(r['config_path']).stem.split('stepcost')[1].strip('-') or 'cpu'}"
        error = at = kept = None
        done, source = t["adam_steps"], "timing check, not a real training"
    role = "check" if not has_checks and stamp not in W0_TRAININGS else "search" if r["training_seed"] == 0 else "attempt"
    if any(gate_result(r["model_sha256"], x) != "not judged" for x in (0.01, 0.001)):
        role = "attempt"
    adam = r["phases"]["adam"]
    # Some CPU step-cost runs and all others have both counters; a missing one stays blank.
    trainings.append({
        "run_id": run_id, "campaign": campaign(run_id), "workload": r["workload_id"], "recipe": recipe,
        "seed": r["training_seed"], "role": role,
        "target": r["accuracy"]["target_relative_l2"] if campaign(run_id) == "W1 rerun" else None,
        "loss_type": t.get("loss", "residual"), "network": p["interface"], "width": p["width"], "depth": p["depth"],
        "cosines": p.get("cosines"), "precision": p["dtype"], "device": p["device"],
        "adam_steps_planned": t["adam_steps"], "adam_steps_done": done, "lbfgs_iterations": t["lbfgs_max_iter"],
        "time_s": m["run"]["elapsed_s"], "cpu_energy_j": joules(m["run"], CPU), "gpu_energy_j": joules(m["run"], GPU),
        "total_energy_j": joules(m["run"]), "mean_power_w": ratio(joules(m["run"]), m["run"]["elapsed_s"]),
        "energy_per_adam_step_j": ratio(joules(adam), done), "time_per_adam_step_ms": ratio(1e3 * adam["elapsed_s"], done),
        "best_val_error": error, "best_at_step": at, "kept_val_error": kept,
        "stop_reason": r["training"]["stop_reason"], "gate_1pct": gate_result(r["model_sha256"], 0.01),
        "gate_0.1pct": gate_result(r["model_sha256"], 0.001), "value_source": source,
    })
    if not has_checks:
        continue
    head = {"run_id": run_id, "campaign": campaign(run_id), "recipe": recipe, "seed": r["training_seed"]}
    for e in c:
        curve.append(head | {
            "phase": e["phase"], "global_step": e["at"], "loss": e["loss"], "largest_gradient": e["grad_max"],
            "val_error_worst": e["val_error"], "val_error_mean": statistics.fmean(e["val_errors"]),
            "val_error_best_pair": min(e["val_errors"]), "elapsed_s": e["elapsed_s"],
            "energy_so_far_j": e["energy_j"][CPU] + e["energy_j"][GPU]})
        pairs += [head | {"global_step": e["at"], "pair": i, "error": v} for i, v in enumerate(e["val_errors"])]
    total = c[-1]["energy_j"][CPU] + c[-1]["energy_j"][GPU]
    for level in (0.05, 0.02, 0.01, 0.005, 0.002, 0.001):
        hit = next((e for e in c if e["val_error"] <= level), None)
        used = hit and hit["energy_j"][CPU] + hit["energy_j"][GPU]
        milestones.append(head | {
            "error_level": level, "first_step": hit and hit["at"], "first_time_s": hit and hit["elapsed_s"],
            "first_energy_j": used, "share_of_training_energy": ratio(used, total)})
write("05-training-runs", "Every PINN training: recipe, cost, best error and gate result", trainings)
write("06-training-curves", "Loss, error, time and energy at every validation check of the W1 trainings", curve)
write("07-training-milestones", "How soon each W1 training reached 5%, 2%, 1%, 0.5%, 0.2% and 0.1%", milestones)
write("08-training-errors-per-pair", "Error of each of the 12 validation pairs at every check", pairs)

convergence = []
for r in trainings:
    mine = [e for e in curve if e["run_id"] == r["run_id"]]
    if not mine:
        continue
    end = mine[-1]["global_step"]

    def quarter(i, key, pick=statistics.median):
        return pick([e[key] for e in mine if (i - 1) * end / 4 < e["global_step"] <= i * end / 4])

    long_enough = len(mine) > 10
    q3, q4 = (quarter(i, "val_error_worst") if long_enough else None for i in (3, 4))
    change = 100 * (q4 / q3 - 1) if long_enough else None
    if not long_enough:
        verdict = "Stopped early at its target, so not run until it levels off"
    elif q4 > 0.05:
        verdict = "Did not reach a usable solution"
    else:
        verdict = "Error levelled off" if abs(change) <= 15 else "Error still fell slowly at the end"
    convergence.append({k: r[k] for k in ("run_id", "campaign", "recipe", "seed", "loss_type")} | {
        "steps_run": end, "error_quarter_2": quarter(2, "val_error_worst") if long_enough else None,
        "error_quarter_3": q3, "error_quarter_4": q4, "change_last_quarter": change,
        "lowest_error_quarter_4": quarter(4, "val_error_worst", min) if long_enough else None,
        "highest_error_quarter_4": quarter(4, "val_error_worst", max) if long_enough else None,
        "loss_quarter_3": quarter(3, "loss") if long_enough else None,
        "loss_quarter_4": quarter(4, "loss") if long_enough else None,
        "best_val_error": r["best_val_error"], "best_at_step": r["best_at_step"], "convergence": verdict})

parts = []
for target in (0.01, 0.001):
    reference = joules(records["20261224T182539Z-make-reference"]["phases"]["val_references"])
    mine = [r for r in trainings if r["campaign"] == "W1 rerun" and r["target"] == target]
    first = [r for r in trainings if r["campaign"] == "W1 first run"]
    split = [r for r in trainings if r["recipe"].startswith("split")]
    rows = {"W1 rerun": {"mean of three training attempts": statistics.fmean(r["total_energy_j"] for r in mine),
                         "validation references": reference}}
    picked = "small" if target == 0.01 else "large"
    rate = 1.0 if target == 0.01 else 1 / 3
    rows["W1 first run"] = {
        "mean of three training attempts": statistics.fmean(r["total_energy_j"] for r in first if r["recipe"] == picked),
        "extra cost of seeds that missed the gate": statistics.fmean(
            r["total_energy_j"] for r in first if r["recipe"] == picked) * (1 / rate - 1),
        "search of the other recipes": sum(r["total_energy_j"] for r in first if r["seed"] == 0 and r["recipe"] != picked),
        "W0 recipe check": sum(r["total_energy_j"] for r in split),
        "validation references": joules(records["20261223T174432Z-make-reference"]["phases"]["val_references"])}
    for name, group in rows.items():
        whole = sum(group.values())
        # The parts must add up to the S_P that analyze.py wrote.
        s_p = next(r["pinn_setup_cost"] for r in every if (r["campaign"], r["target"], r["cost_reading"], r["measure"])
                   == (name, target, "headline", "energy_both_devices"))
        if abs(whole / s_p - 1) > 1e-6:
            raise ValueError(f"S_P of {name} at {target}: parts give {whole}, analysis.json has {s_p}")
        parts += [{"campaign": name, "target": target, "part": k, "energy_j": v, "share": 100 * v / whole}
                  for k, v in group.items()]
write("09-training-cost-breakdown", "What the PINN setup cost S_P is made of; the parts add up to analysis.json", parts)

# ---------------------------------------------------------------- accuracy
summary, heldout = [], []
for r in gates:
    run_id = r["run_id"]
    g = raw(run_id, "gate.json") if campaign(run_id) in ("W1 first run", "W1 rerun") else None
    target = r["accuracy"]["target_relative_l2"]
    step = STEPS.get(solver_step(run_id)) if r["method"] == "classical" else None
    who = {"run_id": run_id, "campaign": campaign(run_id), "workload": r["workload_id"], "target": target,
           "method": r["method"], "solver_step": step, "seed": None}
    if r["method"] == "pinn":
        who["seed"] = next(x["training_seed"] for x in of_kind(["training", "tuning"]) if x["model_sha256"] == r["model_sha256"])
    if g:
        e = sorted(g["errors"], reverse=True)
        worst, second, mean = e[0], e[1], statistics.fmean(e)
        heldout += [who | {"pair": i, "h_top": h[0], "h_bottom": h[1], "error": x, "meets_target": x <= target}
                    for i, (h, x) in enumerate(zip(g["heldout_h"], g["errors"]))]
    else:
        words = r["notes"].replace(",", "").split()
        worst, second, mean = float(words[words.index("error") + 1]), None, float(words[words.index("mean") + 1])
    summary.append(who | {"worst_error": worst, "second_largest_error": second, "mean_error": mean,
                          "margin": target / worst, "passes": r["accuracy"]["passes"]})
write("10-accuracy-gates", "Accuracy gate of every model and solver setting", summary)
write("11-heldout-errors-per-pair", "Error of each of the 20 held-out cooling pairs in every W1 gate", heldout)

# ---------------------------------------------------------------- sweeps
sweep, query_sweep = [], []
for r in of_kind(["sweep"], "W1 first run", "W1 rerun"):
    run_id, d = r["run_id"], raw(r["run_id"], "sweep.json")
    for i, c in enumerate(d["candidates"]):
        chosen = [t for t, by in d["chosen"].items() if by and i in by.values()]
        q = c["per_query"]
        cost = {"query_ms": q and 1e3 * q["elapsed_s"], "query_mj": q and 1e3 * joules(q)}
        base = {"run_id": run_id, "campaign": campaign(run_id)}
        worst = max(c["errors"]) if c["errors"] else None
        if r["method"] == "pinn" or "query_cells" in c:
            query_sweep.append(base | {
                "target": c["target"], "device": d["device"], "candidate": i, "grid": cells(c["query_cells"]),
                "n_cells": c["query_cells"][0] * c["query_cells"][1] * c["query_cells"][2], "fill": c["query_fill"],
                "fill_on": c["fill_on"], "val_error_worst": worst, "passes": c["passes"], **cost, "chosen_for": " ".join(chosen)})
            continue
        sweep.append(base | {
            "solver_step": STEPS[steps[run_id].split("-")[1]] if campaign(run_id) == "W1 rerun" else "First-run solver",
            "candidate": i, "linear_solver": c["method"], "amg_reuse": c.get("amg_reuse"), "rtol": c.get("rtol"),
            "grid": cells(c["n_cells"]), "n_cells": c["n_cells"][0] * c["n_cells"][1] * c["n_cells"][2],
            "val_error_worst": worst, "passes_1pct": c["passes"]["0.01"], "passes_0.1pct": c["passes"]["0.001"],
            "setup_s": c["setup"]["elapsed_s"], "setup_j": joules(c["setup"]), **cost,
            "mean_iterations": statistics.fmean(c["iterations"]) if c["iterations"] and None not in c["iterations"] else None,
            "chosen_for": " ".join(chosen), "failure": c["failure"]})
write("12-solver-settings-tried", "Every classical setting that was tried, with its error and its cost", sweep)
write("13-pinn-query-settings-tried", "Every PINN query grid that was tried; cost is blank where it was not timed", query_sweep)

# ---------------------------------------------------------------- trials
blocks, trial_rows = [], []
for r in of_kind(["trial"]):
    run_id, own = r["run_id"], (CPU,) if r["device_placement"] in (None, "cpu") else (CPU, GPU)
    label = steps.get(run_id, Path(r["config_path"]).stem)
    who = {"run_id": run_id, "campaign": campaign(run_id), "target": r["accuracy"]["target_relative_l2"],
           "method": r["method"], "solver_step": STEPS.get(solver_step(run_id)),
           "trial": int(label[-1]) if run_id in steps else 1}
    mine = []
    for b in r["measurement"]["query_blocks"]:
        n = b["query_count"]
        mine.append(who | {
            "block": b["index"] + 1, "queries": n, "query_ms": 1e3 * b["elapsed_s"] / n,
            "query_cpu_mj": 1e3 * joules(b, CPU) / n, "query_gpu_mj": 1e3 * joules(b, GPU) / n,
            "query_mj": 1e3 * joules(b) / n, "query_own_mj": 1e3 * joules(b, *own) / n,
            "power_w": joules(b) / b["elapsed_s"]})
    blocks += mine
    trials = raw(run_id, "trials.json") if run_id in steps else None
    single = sorted(1e3 * q for b in trials["blocks"] for q in b["query_s"]) if trials else None
    at = (lambda q: single[min(len(single) - 1, int(q * len(single)))]) if single else (lambda q: None)
    mean = {k: statistics.fmean(b[k] for b in mine) for k in ("query_ms", "query_mj", "query_own_mj", "power_w")}
    sd = {k: statistics.stdev(b[k] for b in mine) for k in ("query_ms", "query_mj")}
    trial_rows.append(who | {
        "queries": sum(b["queries"] for b in mine), "query_ms": mean["query_ms"], "sd_query_ms": sd["query_ms"],
        "query_mj": mean["query_mj"], "sd_query_mj": sd["query_mj"], "cv_query_mj": 100 * sd["query_mj"] / mean["query_mj"],
        "query_own_mj": mean["query_own_mj"], "power_w": mean["power_w"], "median_ms": at(0.5), "p95_ms": at(0.95),
        "p99_ms": at(0.99), "max_ms": single[-1] if single else None})
write("14-query-trials-summary", "Cost of one query in every trial, with its spread and its slowest queries", trial_rows)
write("15-query-trials-blocks", "The same for each measured block", blocks)
write("16-quick-check-vs-measurement", "What the quick check said before training, and what was measured", predictions)

# ---------------------------------------------------------------- the study itself
log = []
for i, r in records.items():
    run = r["measurement"]["run"]
    log.append({"run_id": i, "campaign": campaign(i), "workload": r["workload_id"], "step": steps.get(i) or Path(r["config_path"]).stem,
                "run_kind": r["run_kind"], "status": r["status"], "started_at_utc": r["started_at_utc"],
                "ended_at_utc": r["ended_at_utc"], "time_s": run["elapsed_s"], "cpu_energy_j": joules(run, CPU),
                "gpu_energy_j": joules(run, GPU), "total_energy_j": joules(run),
                "mean_power_w": ratio(joules(run), run["elapsed_s"]), "notes": r["notes"]})
write("17-run-log", "Every run of the study in order, failed ones included", log)

activity = {"verification": "Solver verification", "counter_check": "Counter check", "reference": "Reference solutions",
            "sweep": "Search for query settings", "prediction": "Quick check", "tuning": "PINN training", "training": "PINN training",
            "gate": "Accuracy gates", "trial": "Query trials", "analysis": "Analysis"}
groups = {}
for r in log:
    groups.setdefault((r["campaign"], activity[r["run_kind"]]), []).append(r)
energy = []
for (camp, act), rs in groups.items():
    total = sum((r["cpu_energy_j"] or 0) + (r["gpu_energy_j"] or 0) for r in rs)
    energy.append({"campaign": camp, "activity": act, "runs": len(rs), "time_h": sum(r["time_s"] or 0 for r in rs) / 3600,
                   "total_kj": total / 1e3, "total_kwh": total / 3.6e6,
                   "runs_without_gpu_counter": sum(r["cpu_energy_j"] is not None and r["gpu_energy_j"] is None for r in rs),
                   "runs_without_energy": sum(r["cpu_energy_j"] is None for r in rs)})
write("18-study-energy", "Electricity of the entire study by activity", energy)

verify = []
for name, c in raw("20261224T182529Z-verify-classical", "verification.json")["cases"].items():
    verify += [{"case": name, "level": i + 1, "grid": cells(g), "error": e, "order": c["orders"][i - 1] if i else None}
               for i, (g, e) in enumerate(zip(c["n_cells"], c["errors"]))]
write("19-solver-verification", "Solver error against exact solutions on finer and finer grids", verify)
d = raw("20261224T182539Z-make-reference", "refinement.json")
write("20-reference-check", "Estimated error of the reference solutions",
      [{"set": s, "pair": i, "error_estimate": e, "observed_order": o} for s, key in (("validation", "val"), ("held-out", "heldout"))
       for i, (e, o) in enumerate(zip(d[f"{key}_estimate"], d[f"{key}_order"]))])

env = records["20261224T185058Z-train-pinn-seed-0"]["environment"]
cfg = tomllib.loads((ROOT / "configs/w1-rerun.toml").read_text())
prob, par = cfg["problem"], cfg["params"]
facts = {k: env[k] for k in ("cpu", "gpu", "gpu_driver", "gpu_power_limit_w", "memory", "os", "python", "pytorch", "numpy",
                             "scipy", "pyamg", "measurement_tool")} | {
    "chip size (mm)": "x".join(f"{1e3 * s:g}" for s in prob["size_m"]),
    "layer borders in z (mm)": " ".join(f"{1e3 * z:g}" for z in prob["layer_z_m"]),
    "conductivity per layer (W/(m K))": " ".join(f"{k:g}" for k in prob["k_w_per_mk"]),
    "heat sources": len(prob["sources"]),
    "total heat (W)": f"{sum(s[6] * (s[1] - s[0]) * (s[3] - s[2]) * (s[5] - s[4]) for s in prob['sources']):.4g}",
    "cooling range of both faces (W/(m2 K))": f"{par['h_min']:g} to {par['h_max']:g}",
    "validation pairs": par["n_val"] + 4, "held-out pairs": par["n_heldout"],
    "output grid points": f"{cells(cfg['grid_out']['n_xyz'])} = 571256", "accuracy targets": "0.01 and 0.001",
    "gate rule": "the worst of the 20 held-out pairs decides", "seeds": "0, 1, 2",
    "trials per method and target": "2 trials of 10 blocks, in mirrored order", "drift limit per block": 0.01,
    "energy counters": "CPU package and GPU board"}
write("21-setup-and-machine", "The machine, the chip and the rules of the W1 rerun", [{"item": k, "value": v} for k, v in facts.items()])

write("22-training-convergence", "Did each W1 training converge? Error and loss in the later quarters of the steps", convergence)

with open(PACK / "tables" / "00-data-dictionary.csv", "w", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["table", "rows", "what_it_shows", "column", "unit", "meaning"])
    out.writerows([[f"{n}.csv", k, about, c, *COLUMNS[c]] for n, about, fields, k in index for c in fields])
for name, about, fields, k in index:
    print(f"{name:40} {k:6} rows  {about}")
