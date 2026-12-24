"""Tests for scripts/predict_break_even.py on a small W1-like case with a clock counter and a synthetic sweep."""

import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

import numpy as np

from pinn_energy_break_even import crossover, problems
from test_gate import run_script
from test_measure import ROOT, fake_powercap, make_root, records, write_config
from test_run_trials import FAKE_COUNTER
from test_train_pinn import options

sys.path.insert(0, str(ROOT / "scripts"))
import run_w1  # noqa: E402

W1 = tomllib.loads((ROOT / "tests" / "fixtures" / "w1-like.toml").read_text(encoding="utf-8"))
FIXTURE = tomllib.loads((ROOT / "tests" / "fixtures" / "w1-like-pinn.toml").read_text(encoding="utf-8"))
# core sits inside package-0 and is not in [predict] counters, so it must stay out of every sum.
CORE = 1.0e6
CHEAP, DEAR = 1.0e-9, 10.0


def candidate(query):
    return {"setup": {"energy_j": {"package-0": 0.5, "core": CORE}, "elapsed_s": 0.5},
            "per_query": {"energy_j": {"package-0": query, "core": CORE}, "elapsed_s": query}}


# At the loose target a classical query costs far more than a PINN query, at the tight one far less.
SWEEP = {"candidates": [candidate(DEAR), candidate(CHEAP)],
         "chosen": {"0.01": {"by_energy": 0, "by_runtime": 0}, "0.001": {"by_energy": 1, "by_runtime": 1}}}


class PredictBreakEvenTest(unittest.TestCase):
    def setUp(self):
        self.root = make_root(Path(self.enterContext(tempfile.TemporaryDirectory())))
        fake_powercap(self.root / "powercap", {"package-0": 0, "core": 0})
        problem, sets = problems.load_problem(W1), problems.parameter_sets(W1)
        G = problems.output_grid(W1, problem)
        np.savez(self.root / "refs.npz", val_h=sets["val"], val_rise_k=np.ones((len(sets["val"]), len(G))), coords_m=G)
        (self.root / "sweep.json").write_text(json.dumps(SWEEP), encoding="utf-8")

    def predict(self, **changes):
        train = {**FIXTURE["train"], "adam_steps": 400, "lbfgs_max_iter": 200, "val_every": 100}
        recipes = [
            {"name": "plain", "pinn": FIXTURE["pinn"], "train": train},
            {"name": "short", "pinn": FIXTURE["pinn"], "train": {**train, "adam_steps": 100, "lbfgs_max_iter": 0}},
            {"name": "diverges", "pinn": FIXTURE["pinn"], "train": {**train, "lr": 1e200}},
        ]
        table = {"threads": 1, "seed": 0, "targets": [0.01, 0.001], "counters": ["package-0"], "sweep_path": "sweep.json",
                 "references_path": "refs.npz", "recipes": recipes, "min_window_s": 0.05, "probe_steps": 20, "fixed_j": 7.0,
                 "fixed_s": 7.0, "p_pass": [1.0, 0.5], "margin": 0.05, "planned_queries": 1000, **changes}
        extra = run_w1.toml({"pinn": {"device": "cpu"}, "predict": table, **W1})
        config = write_config(self.root, self.root / "powercap", kind="prediction", extra=extra)
        done = run_script("predict_break_even.py", "--config", config, "--root", self.root, prefix=["-c", FAKE_COUNTER])
        return done, records(self.root)[-1]

    def result(self, record):
        [artifact] = record["raw_artifacts"]
        return json.loads((self.root / artifact["path"]).read_text(encoding="utf-8"))

    def test_help(self):
        self.assertEqual(options("predict_break_even.py"), {"--help", "--config", "--root"})

    def test_predicts_from_unit_costs_and_leaves_out_a_recipe_that_diverges(self):
        done, record = self.predict()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual((record["status"], record["run_kind"]), ("completed", "prediction"))
        result = self.result(record)
        self.assertEqual(list(result["skipped"]), ["diverges"])
        self.assertEqual([(r["recipe"], r["target"]) for r in result["rows"]],
                         [("plain", 0.01), ("plain", 0.001), ("short", 0.01), ("short", 0.001)])
        for unit in ("J", "s"):
            costs = result["unit_costs"]["plain"][unit]
            self.assertTrue(all(costs[k] > 0 for k in ("query", "check", "adam", "lbfgs")), costs)
            attempts = {n: a[unit] for n, a in result["attempts"].items()}
            self.assertGreater(attempts["plain"], attempts["short"])
            loose, tight = (r[unit] for r in result["rows"][:2])
            # The clock counter gives 1 J per second, so both units see the same crossing and no crossing.
            self.assertEqual((loose["outcome"], tight["outcome"]), ("crossing", "no_crossing"))
            self.assertAlmostEqual(loose["t_tune"], 7.0 + attempts["short"], delta=1e-9)
            self.assertAlmostEqual(loose["s_p"][1], loose["t_tune"] + 2 * attempts["plain"], delta=1e-9)
            self.assertEqual(loose["n_star"][0], crossover.n_star(loose["s_p"][0], loose["e_p"], 0.5, DEAR))
            self.assertEqual(tight["n_star"], [None, None])

        # A run on another device takes the step costs from the first and measures only its queries.
        path = f"experiments/records/{record['run_id']}.json"
        done, second = self.predict(probe_record=path)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.result(second)["attempts"], result["attempts"])
        self.assertNotIn("adam", self.result(second)["unit_costs"]["plain"]["J"])

    def test_one_prediction_can_hold_several_solvers(self):
        cheap = {**SWEEP, "chosen": {t: {"by_energy": 1, "by_runtime": 1} for t in SWEEP["chosen"]}}
        (self.root / "cheap.json").write_text(json.dumps(cheap), encoding="utf-8")
        done, record = self.predict(targets=[0.01], sweep_paths={"slow": "sweep.json", "fast": "cheap.json"})
        self.assertEqual(done.returncode, 0, done.stderr)
        rows = [r for r in self.result(record)["rows"] if r["recipe"] == "plain"]
        self.assertEqual([(r["solver"], r["s"]["outcome"]) for r in rows], [("slow", "crossing"), ("fast", "no_crossing")])
        # Every solver is compared with the same measured PINN query.
        self.assertEqual(rows[0]["s"]["e_p"], rows[1]["s"]["e_p"])

    def test_exception_gives_a_failed_record(self):
        (self.root / "sweep.json").unlink()
        done, record = self.predict()
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(record["status"], "failed")
        self.assertIn("sweep.json", record["failure_or_stop_reason"])


if __name__ == "__main__":
    unittest.main()
