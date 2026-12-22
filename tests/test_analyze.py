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


def run_analyze(root, recs):
    for r in recs:
        (root / "input").mkdir(exist_ok=True)
        (root / "input" / f"{r['run_id']}.json").write_text(json.dumps(r), encoding="utf-8")
    paths = [f"input/{r['run_id']}.json" for r in recs]
    extra = (
        f"\n[analysis]\nthreads = 1\nrecords = {json.dumps(paths)}\ncounters = {json.dumps(COUNTERS)}\n"
        "n_resamples = 199\nconfidence = 0.95\nseed = 0\ndrift_max = 0.01\n"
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
            self.assertEqual((cell["n_star"], cell["outcome"]), (None, "no_crossing"))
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
        self.assertEqual([c for c in cells if c["target"] == B], [{"target": B, "gate_missed": ["pinn"]}])
        self.assertEqual({c["pinn_placement"] for c in cells if c["target"] == A}, {"cpu", "gpu"})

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
