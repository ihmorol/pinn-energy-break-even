"""Tests for scripts/analyze.py, run as a subprocess on synthetic schema 2 records in a temporary root."""

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_measure import ROOT, make_root, records, write_config

sys.path.insert(0, str(ROOT / "scripts"))
from run_w1 import toml_value  # noqa: E402

TEMPLATE = json.loads((ROOT / "experiments" / "run-template.json").read_text(encoding="utf-8"))
COUNTERS = ["package-0", "gpu-0"]
A, B = 0.01, 0.001


def window(energy_j, elapsed_s):
    # core sits inside package-0, so analyze.py must leave it out of the sum.
    return {"energy_j": {"package-0": energy_j / 2, "gpu-0": energy_j / 2, "core": 1000.0}, "elapsed_s": elapsed_s}


def record(run_id, kind, status="completed", target=None, method="pinn", placement=None, run=(1.0, 1.0),
           setup=(0.0, 0.0), blocks=(), passes=None, model=None):
    r = copy.deepcopy(TEMPLATE)
    r.update(is_template=False, run_id=run_id, status=status, run_kind=kind, method=method,
             device_placement=placement, model_sha256=model, parameter_set_sha256="p", output_grid_sha256="g", problem_sha256="q")
    r["protocol"]["commit"] = "c"
    r["accuracy"].update(target_relative_l2=target, passes=passes)
    r["measurement"]["run"].update(window(*run))
    r["measurement"]["setup"].update(window(*setup))
    r["measurement"]["query_blocks"] = [
        {"index": i, "query_count": 10, "source_kind": "counter", **window(e, s)} for i, (e, s) in enumerate(blocks)
    ]
    if status != "completed":
        r["failure_or_stop_reason"] = "RuntimeError: test"
    return r


def record_old(run_id):
    r = record(run_id, "tuning", run=(100.0, 10.0))
    r["protocol"]["commit"] = "old"
    return r


def target_of(r):
    return r["accuracy"]["target_relative_l2"]


def attempt(run_id, target, run):
    """A completed training record and the passing gate record that judged its model."""
    return [
        record(run_id, "training", target=target, run=run, model=f"model-{run_id}"),
        record(f"gate-{run_id}", "gate", target=target, passes=True, model=f"model-{run_id}"),
    ]


def study():
    """Target A crosses; target B has the PINN cheaper first and classical cheaper later."""
    flat_pinn, flat_classical = [(2.0, 0.5)] * 3, [(20.0, 1.0)] * 3
    return [
        record("tune", "tuning", run=(100.0, 10.0)),
        *attempt("train-a1", A, (200.0, 20.0)),
        *attempt("train-a2", A, (200.0, 20.0)),
        # Diverged: no model and no gate record.
        record("train-a3", "training", status="failed", target=A, run=(100.0, 10.0)),
        # A failed gate and a pass at another target do not make this attempt pass at A.
        record("train-a4", "training", target=A, run=(100.0, 10.0), model="model-a4"),
        record("gate-a4", "gate", target=A, passes=False, model="model-a4"),
        record("gate-a4-b", "gate", target=B, passes=True, model="model-a4"),
        record("pinn-a1", "trial", target=A, placement="gpu", blocks=flat_pinn),
        record("pinn-a2", "trial", target=A, placement="gpu", blocks=flat_pinn),
        record("pinn-a3", "trial", status="failed", target=A, placement="gpu", blocks=flat_pinn[:1]),
        record("pinn-a4", "trial", target=A, placement="cpu", blocks=[(2.0, 0.5), (3.0, 0.75), (4.0, 1.0)]),
        record("cl-a1", "trial", target=A, method="classical", placement="cpu", setup=(10.0, 1.0), blocks=flat_classical),
        record("cl-a2", "trial", target=A, method="classical", placement="cpu", setup=(10.0, 1.0), blocks=flat_classical),
        *attempt("train-b1", B, (20.0, 2.0)),
        *attempt("train-b2", B, (20.0, 2.0)),
        record("pinn-b1", "trial", target=B, placement="gpu", blocks=[(30.0, 2.0)] * 3),
        record("pinn-b2", "trial", target=B, placement="gpu", blocks=[(30.0, 2.0)] * 3),
        record("cl-b1", "trial", target=B, method="classical", placement="cpu", setup=(400.0, 52.0), blocks=flat_classical),
        record("cl-b2", "trial", target=B, method="classical", placement="cpu", setup=(400.0, 52.0), blocks=flat_classical),
    ]


def run_analyze(root, recs, **analysis):
    for r in recs:
        (root / "input").mkdir(exist_ok=True)
        (root / "input" / f"{r['run_id']}.json").write_text(json.dumps(r), encoding="utf-8")
    # A record that an [analysis] key names is read through that key only.
    named = {*analysis.get("other_tuning", ()), analysis.get("val_references"),
             *(p for paths in analysis.get("setup_sweeps", {}).values() for p in paths)}
    paths = [p for r in recs if (p := f"input/{r['run_id']}.json") not in named]
    extra = (
        f"\n[analysis]\nthreads = 1\nrecords = {json.dumps(paths)}\ncounters = {json.dumps(COUNTERS)}\n"
        "n_resamples = 199\nconfidence = 0.95\nseed = 0\ndrift_max = 0.01\n"
        + "".join(f"{key} = {toml_value(value)}\n" for key, value in analysis.items())
    )
    config = write_config(root, root / "powercap", kind="analysis", zones=[], extra=extra)
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    return subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts" / "analyze.py"), "--config", str(config), "--root", str(root)],
        env=env, capture_output=True, text=True, timeout=120,
    )


class AnalyzeTest(unittest.TestCase):
    def new_root(self):
        return make_root(Path(self.enterContext(tempfile.TemporaryDirectory())))

    def test_n_star_in_j_and_s_side_by_side_and_failed_runs_listed(self):
        root = self.new_root()
        done = run_analyze(root, study())
        self.assertEqual(done.returncode, 0, done.stderr)
        [rec] = records(root)
        self.assertEqual((rec["status"], rec["run_kind"], rec["problem_sha256"]), ("completed", "analysis", "q"))
        [artifact] = rec["raw_artifacts"]
        data = (root / artifact["path"]).read_bytes()
        self.assertEqual(artifact["sha256"], hashlib.sha256(data).hexdigest())
        result = json.loads(data)
        self.assertEqual(
            [(f["run_id"], f["status"]) for f in result["failed_or_stopped"]],
            [("train-a3", "failed"), ("pinn-a3", "failed")],
        )
        cells = {(c["target"], c["pinn_placement"], c["classical_placement"]): c for c in result["cells"]}
        self.assertEqual(set(cells), {(B, "gpu", "cpu"), (A, "cpu", "cpu"), (A, "gpu", "cpu")})

        crossing = cells[A, "gpu", "cpu"]
        self.assertNotIn("n_star", crossing)
        # Sums and divisions of decimal values; a few roundings each.
        # J: S_P = 100 + mean(200, 200, 100, 100) / (2/4) = 400, e_P = 0.2, S_C = 10, e_C = 2.
        # s: S_P = 10 + mean(20, 20, 10, 10) / (2/4) = 40, e_P = 0.05, S_C = 1, e_C = 0.1.
        for unit, expected in (("J", 390 / 1.8), ("s", 39 / 0.05)):
            cell = crossing[unit]
            self.assertEqual(cell["p_pass"], 0.5)
            self.assertAlmostEqual(cell["n_star"], expected, delta=1e-9 * expected)
            self.assertEqual(cell["n_measured_max"], 30)
            self.assertEqual(cell["outcome"], "crossing_extrapolated")
        self.assertNotAlmostEqual(crossing["J"]["n_star"], crossing["s"]["n_star"])

        drifting = cells[A, "cpu", "cpu"]
        for unit in ("J", "s"):
            self.assertFalse(drifting[unit]["linear_model_ok"])
            self.assertNotIn("n_star", drifting[unit])

        # Reverse crossing: (S_C - S_P) / (e_P - e_C) = (400 - 120) / (3 - 2) in J and (52 - 12) / (0.2 - 0.1) in s.
        for unit, expected in (("J", 280.0), ("s", 400.0)):
            cell = cells[B, "gpu", "cpu"][unit]
            self.assertEqual((cell["n_star"], cell["outcome"]), (None, "cheaper_at_first"))
            self.assertAlmostEqual(cell["reverse_crossing"], expected, delta=1e-9 * expected)

    def test_diverged_training_record_lowers_pass_rate(self):
        recs = [r for r in study() if r["run_id"] not in ("train-a4", "gate-a4", "gate-a4-b")]
        p_pass = {}
        for name, kept in (("without", [r for r in recs if r["run_id"] != "train-a3"]), ("with", recs)):
            root = self.new_root()
            done = run_analyze(root, kept)
            self.assertEqual(done.returncode, 0, done.stderr)
            result = json.loads(next(root.glob("outputs/*/analysis.json")).read_text(encoding="utf-8"))
            [cell] = [c for c in result["cells"] if (c["target"], c["pinn_placement"]) == (A, "gpu")]
            p_pass[name] = cell["J"]["p_pass"]
        self.assertEqual(p_pass["without"], 1.0)
        # Two passing attempts out of three.
        self.assertAlmostEqual(p_pass["with"], 2 / 3, delta=1e-12)

    def test_target_missed_at_the_gate_is_reported_and_leaves_the_other_target(self):
        # The W0 pilot case: classical trials exist at B, but the PINN missed the gate there, so it has no trials.
        recs = [r for r in study() if r["run_id"] not in ("gate-train-b1", "gate-train-b2", "gate-a4-b", "pinn-b1", "pinn-b2")]
        missed = record("gate-b1", "gate", target=B, passes=False, model="model-train-b1")
        root = self.new_root()
        done = run_analyze(root, [*recs, missed])
        self.assertEqual(done.returncode, 0, done.stderr)
        cells = json.loads(next(root.glob("outputs/*/analysis.json")).read_text(encoding="utf-8"))["cells"]
        # The tuning run and both attempts at B: 100 + 20 + 20 J and 10 + 2 + 2 s.
        spent = {"J": 140.0, "s": 14.0}
        self.assertEqual([c for c in cells if c["target"] == B],
                         [{"target": B, "gate_missed": ["pinn"], "pinn_setup_spent": spent}])
        self.assertEqual({c["pinn_placement"] for c in cells if c["target"] == A}, {"cpu", "gpu"})

    def test_seed_0_counts_once_and_other_tuning_and_validation_references_are_charged(self):
        crossing = [r for r in study() if target_of(r) == A and r["run_id"] not in ("train-a3", "train-a4", "gate-a4", "pinn-a4")]
        # Two tuning runs; the picked one is also the first attempt. The W0 check has the hashes of another problem.
        picked = record("tune-picked", "tuning", target=A, run=(200.0, 20.0), model="model-tune-picked")
        gate = record("gate-picked", "gate", target=A, passes=True, model="model-tune-picked")
        w0 = record("w0-check", "training", run=(30.0, 3.0))
        w0.update(problem_sha256="another", parameter_set_sha256="another")
        refs = record("refs", "reference")
        refs["phases"] = {"val_references": window(70.0, 7.0), "heldout_references": window(1e6, 1e6)}
        root = self.new_root()
        recs = [record("tune", "tuning", run=(100.0, 10.0)), picked, gate, w0, refs, *crossing]
        attempts = [f"input/{name}.json" for name in ("tune-picked", "train-a1", "train-a2")]
        done = run_analyze(root, recs, attempts=attempts, other_tuning=["input/w0-check.json"],
                           val_references="input/refs.json")
        self.assertEqual(done.returncode, 0, done.stderr)
        [cell] = json.loads(next(root.glob("outputs/*/analysis.json")).read_text(encoding="utf-8"))["cells"]
        # J: tuning 100 + 30, references 70, three passing attempts of 200 each. s: a tenth of each.
        for unit, scale in (("J", 1.0), ("s", 0.1)):
            self.assertEqual(cell[unit]["p_pass"], 1.0)
            self.assertAlmostEqual(cell[unit]["t_tune"], 200.0 * scale, delta=1e-9)
            self.assertAlmostEqual(cell[unit]["s_p"], 400.0 * scale, delta=1e-9)
            self.assertAlmostEqual(cell["without_val_references"][unit]["s_p"], 330.0 * scale, delta=1e-9)
        done = run_analyze(self.new_root(), crossing, attempts=["input/tune-picked.json"])
        self.assertIn("are not in records", done.stderr)

    def test_sweeps_are_charged_to_their_method_and_the_gpu_can_be_left_out_of_a_cpu_method(self):
        recs = [r for r in study() if target_of(r) == A and r["run_id"] not in ("train-a3", "train-a4", "gate-a4", "pinn-a4")]
        # Trainings of an earlier protocol version, and the sweeps and trials of a later one.
        for r in recs:
            r["protocol"]["commit"] = "old" if r["run_kind"] in ("training", "gate") else "new"
        sweeps = {"pinn": record("sweep-p", "sweep", run=(40.0, 4.0)), "classical": record("sweep-c", "sweep", run=(60.0, 6.0))}
        for r in sweeps.values():
            r["protocol"]["commit"] = "new"
        paths = {m: [f"input/{r['run_id']}.json"] for m, r in sweeps.items()}
        root = self.new_root()
        done = run_analyze(root, [record_old("tune"), *recs, *sweeps.values()], setup_sweeps=paths,
                           protocol_commits=["new", "old"])
        self.assertEqual(done.returncode, 0, done.stderr)
        [cell] = json.loads(next(root.glob("outputs/*/analysis.json")).read_text(encoding="utf-8"))["cells"]
        # J: tuning 100, sweep 40, two passing attempts of 200 each; S_C = 10 + 60, e_P = 0.2, e_C = 2.
        self.assertAlmostEqual(cell["J"]["s_p"], 340.0, delta=1e-9)
        self.assertAlmostEqual(cell["J"]["s_c"], 70.0, delta=1e-9)
        self.assertAlmostEqual(cell["J"]["n_star"], 270.0 / 1.8, delta=1e-9)
        self.assertAlmostEqual(cell["s"]["n_star"], (34.0 - 7.0) / 0.05, delta=1e-9)
        self.assertAlmostEqual(cell["without_sweeps"]["J"]["n_star"], 290.0 / 1.8, delta=1e-9)
        self.assertAlmostEqual(cell["attempts_only"]["J"]["n_star"], 190.0 / 1.8, delta=1e-9)
        # Half of every window is the GPU board, which the solver on the CPU does not use: e_C = 1 and S_C = 60 + 5.
        self.assertEqual(set(cell["active_devices"]), {"J"})
        self.assertAlmostEqual(cell["active_devices"]["J"]["n_star"], (340.0 - 65.0) / 0.8, delta=1e-9)
        done = run_analyze(self.new_root(), [record_old("tune"), *recs], protocol_commits=["new"])
        self.assertIn("the records name the protocol versions", done.stderr)

    def test_missing_trials_without_a_missed_gate_are_refused(self):
        root = self.new_root()
        done = run_analyze(root, [r for r in study() if r["run_id"] not in ("pinn-b1", "pinn-b2")])
        self.assertNotEqual(done.returncode, 0)
        self.assertIn(f"target {B}: needs training attempts", done.stderr)

    def test_records_with_different_hashes_are_refused(self):
        for key in ("problem_sha256", "protocol.commit"):
            with self.subTest(key):
                root = self.new_root()
                recs = study()
                if key == "protocol.commit":
                    recs[3]["protocol"]["commit"] = "other"
                else:
                    recs[3][key] = "other"
                done = run_analyze(root, recs)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn(f"records must share one {key}", done.stderr)
                [rec] = records(root)
                self.assertEqual(rec["status"], "failed")
                self.assertEqual(rec["raw_artifacts"], [])


if __name__ == "__main__":
    unittest.main()
