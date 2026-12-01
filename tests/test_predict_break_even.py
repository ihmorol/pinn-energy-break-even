"""Tests for scripts/predict_break_even.py on configs/w0-predict.toml, with a synthetic sweep and pilot records."""

import copy
import hashlib
import io
import json
import re
import tempfile
import tomllib
import unittest
from pathlib import Path

import torch

from pinn_energy_break_even import pinn, problems
from test_measure import ROOT, fake_powercap, make_root, records
from test_train_pinn import PAST, PAST_ID, options, run_script

TEMPLATE = json.loads((ROOT / "experiments" / "run-template.json").read_text(encoding="utf-8"))
# Synthetic pilot curve error = A * cost**-B + FLOOR, cost in J; the same checks took cost / J_PER_S seconds.
A, B, FLOOR, J_PER_S = 1.0, 0.5, 2.0e-3, 50.0
# core sits inside package-0 and is not in the test's [predict] counters, so it must stay out of every sum.
CORE = 1.0e6
SWEEP = {
    "candidates": [
        {"setup": {"energy_j": {"package-0": 100.0, "core": CORE}, "elapsed_s": 50.0},
         "per_query": {"energy_j": {"package-0": 5.0, "core": CORE}, "elapsed_s": 1.0}},
        {"setup": {"energy_j": {"package-0": 300.0, "core": CORE}, "elapsed_s": 10.0},
         "per_query": {"energy_j": {"package-0": 8.0, "core": CORE}, "elapsed_s": 0.5}},
    ],
    "chosen": {repr(1.0e-2): {"by_energy": 0, "by_runtime": 1}, repr(1.0e-3): {"by_energy": 1, "by_runtime": 0}},
}


def write(root, name, data):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return {"path": name, "sha256": hashlib.sha256(data).hexdigest()}


def pilot(root, cfg, seed, costs_j):
    """A completed pilot training record with its checks and model files; returns the record path."""
    checks = [
        {"phase": "adam", "step": i, "val_error": A * c**-B + FLOOR, "elapsed_s": c / J_PER_S,
         "energy_j": {"package-0": c, "core": CORE}}
        for i, c in enumerate(costs_j)
    ]
    model = pinn.Model(cfg["pinn"], pinn.scaled(problems.load_problem(cfg), cfg["pinn"]), seed)
    buffer = io.BytesIO()
    torch.save(model.state_dict(), buffer)
    r = copy.deepcopy(TEMPLATE)
    r.update(is_template=False, run_id=f"pilot-{seed}", status="completed", run_kind="training", training_seed=seed,
             **problems.record_hashes(cfg))
    r["raw_artifacts"] = [
        write(root, f"pilot-{seed}/checks.json", json.dumps(checks).encode()),
        write(root, f"pilot-{seed}/model.pt", buffer.getvalue()),
    ]
    r.update(model_path=r["raw_artifacts"][1]["path"], model_sha256=r["raw_artifacts"][1]["sha256"])
    write(root, f"pilot-{seed}.json", json.dumps(r).encode())
    return f"pilot-{seed}.json"


def predict_root(folder):
    """Temporary root with fake counters, the sweep, two pilot records and configs/w0-predict.toml pointing at them."""
    root = make_root(folder)
    text = (ROOT / "configs" / "w0-predict.toml").read_text(encoding="utf-8")
    cfg = tomllib.loads(text)
    paths = [pilot(root, cfg, 1, [10.0, 40.0, 160.0, 640.0]), pilot(root, cfg, 2, [20.0, 80.0, 320.0, 1280.0])]
    write(root, "sweep.json", json.dumps(SWEEP).encode())
    values = {
        "powercap_root": fake_powercap(root / "powercap", {"package-0": 1000, "core": 500}).as_posix(),
        "gpu": False,
        "counters": ["package-0"],
        "sweep_path": "sweep.json",
        "pilot_records": paths,
    }
    for key, value in values.items():
        text, count = re.subn(rf"^{key} = .*$", f"{key} = {json.dumps(value)}", text, flags=re.M)
        if count != 1:
            raise ValueError(f"configs/w0-predict.toml has {count} lines for {key}")
    config = root / "configs" / "w0-predict.toml"
    config.parent.mkdir()
    config.write_text(text, encoding="utf-8")
    return root, config


def predict(root, config, at=None):
    return run_script("predict_break_even.py", "--config", config, "--root", root, at=at)


class PredictBreakEvenTest(unittest.TestCase):
    def setUp(self):
        self.root, self.config = predict_root(Path(self.enterContext(tempfile.TemporaryDirectory())))

    def test_help(self):
        self.assertEqual(options("predict_break_even.py"), {"--help", "--config", "--root"})

    def test_writes_n_star_in_j_and_s_per_target_and_flags_unreachable(self):
        done = predict(self.root, self.config)
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(self.root)
        self.assertEqual((record["status"], record["run_kind"]), ("completed", "prediction"))
        block = record["measurement"]["query_block"]
        self.assertEqual((block["query_count"], block["source_kind"]), (1000, "counter"))
        [artifact] = record["raw_artifacts"]
        path = self.root / artifact["path"]
        self.assertEqual(path.name, "prediction.json")
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), artifact["sha256"])
        result = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(result["started_at_utc"], record["started_at_utc"])
        self.assertEqual(result["pilot_records"], ["pilot-1", "pilot-2"])
        self.assertIsNone(result["interval"])

        costs_j = [10.0, 40.0, 160.0, 640.0, 20.0, 80.0, 320.0, 1280.0]
        expected = {
            "J": {"cost": costs_j, "s_c": [100.0, 300.0], "e_c": [5.0, 8.0], "scale": 1.0},
            "s": {"cost": [c / J_PER_S for c in costs_j], "s_c": [10.0, 50.0], "e_c": [0.5, 1.0], "scale": J_PER_S},
        }
        for unit, want in expected.items():
            with self.subTest(unit=unit):
                out = result[unit]
                inputs = out["inputs"]
                for key in ("cost", "s_c", "e_c"):
                    self.assertEqual(inputs[key], want[key], key)
                if unit == "J":
                    # The fake counters do not move during the query block, so e_P in J is exactly 0.
                    self.assertEqual(inputs["e_p"], 0.0)
                else:
                    self.assertGreater(inputs["e_p"], 0.0)
                reachable, unreachable = out["targets"]
                self.assertEqual((reachable["target"], unreachable["target"]), (1.0e-2, 1.0e-3))
                self.assertTrue(unreachable["unreachable"])
                self.assertFalse(reachable["unreachable"])
                # error = A (scale c)**-B + FLOOR reaches the target at c = (A / (target - FLOOR))**(1 / B) / scale.
                t_attempt = (A / (1.0e-2 - FLOOR)) ** (1 / B) / want["scale"]
                s_p = inputs["t_tune"] + t_attempt / inputs["p_pass"]
                n_star = (s_p - want["s_c"][0]) / (want["e_c"][0] - inputs["e_p"])
                # Noise-free data: the fit gives about 1e-9 here, and 1e-6 leaves room for the curve_fit stop tolerance.
                self.assertAlmostEqual(reachable["t_attempt"] / t_attempt, 1.0, delta=1e-6)
                self.assertAlmostEqual(reachable["n_star"] / n_star, 1.0, delta=1e-6)

    def test_existing_run_folder_is_refused(self):
        existing = self.root / "outputs" / f"{PAST_ID}-predict-break-even"
        existing.mkdir(parents=True)
        done = predict(self.root, self.config, at=PAST)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("FileExistsError", done.stderr)
        self.assertEqual(list(existing.iterdir()), [])
        self.assertFalse((self.root / "experiments" / "records").exists())

    def test_exception_gives_a_failed_record(self):
        (self.root / "sweep.json").unlink()
        done = predict(self.root, self.config)
        self.assertNotEqual(done.returncode, 0)
        [record] = records(self.root)
        self.assertEqual(record["status"], "failed")
        self.assertIn("sweep.json", record["failure_or_stop_reason"])


if __name__ == "__main__":
    unittest.main()
