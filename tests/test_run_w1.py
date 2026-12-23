"""Tests for scripts/run_w1.py: the choices between runs, and the whole W1 order on a tiny W0 case with fake counters.

The tiny case checks the plumbing, not accuracy or energy. One recipe diverges, the PINN passes the loose target and
misses the tight one, and a second call must find every step done.
"""

import collections
import json
import shutil
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

from test_end_to_end import E2E, W0
from test_gate import run_script
from test_measure import ROOT, fake_powercap, make_root, records
from test_run_queue import git
from test_run_trials import FAKE_COUNTER

sys.path.insert(0, str(ROOT / "scripts"))
import run_queue  # noqa: E402
import run_w1  # noqa: E402

LOOSE, TIGHT = 1.0, 0.02
RECIPES = 'recipes = [{ name = "start" }, { name = "diverges", train = { lr = 1e200 } }]\n'


def fixture(name):
    return tomllib.loads((E2E / f"{name}.toml").read_text(encoding="utf-8"))


def write_settings(root):
    """configs/tiny-run.toml and its source configs under root, from the end-to-end fixtures; returns its path."""
    configs = root / "configs"
    configs.mkdir()
    shutil.copyfile(ROOT / "configs" / "w0-verify.toml", configs / "w0-verify.toml")
    shared = tomllib.loads(W0)
    meters = {"powercap_root": (root / "powercap").as_posix(), "zones": ["package-0", "core"], "gpu": False,
              "poll_s": 60.0, "idle_s": 0.05}
    targets = {"targets": [LOOSE, TIGHT]}
    for name in ("reference", "sweep"):
        tables = fixture(name)
        tables["gate"].update(targets)
        (configs / f"{name}.toml").write_text(run_w1.toml({**tables, **shared}), encoding="utf-8")
    no_meters = {"zones": [], "gpu": False, "poll_s": 1.0, "no_energy_claim_kinds": ["analysis"]}
    tables = {"run": {"kind": "analysis"}, "measure": no_meters, **fixture("analyze")}
    (configs / "analyze.toml").write_text(run_w1.toml(tables), encoding="utf-8")
    trials = fixture("trials")["trials"]
    predict = {k: v for k, v in fixture("predict")["predict"].items() if k in ("threads", "predictor_model", "p_pass")}
    settings = {
        "sources": {"verify": "configs/w0-verify.toml", "reference": "configs/reference.toml",
                    "sweep": "configs/sweep.toml", "analyze": "configs/analyze.toml", "other_tuning": []},
        "cap": {"hours": 1.0, "kilojoules": 100.0},
        "measure": meters,
        **fixture("pinn"),
        **fixture("train"),
        "seeds": {"search": 0, "full": [1], "pilot": [0]},
        "predict": {**predict, "fraction": 0.5, "query_count": 10},
        "gate": {**targets, "rule": "worst", "quantile": 0.95, "threads": 1},
        "trials": {"placements": ["cpu"], "pinn_threads": 1, "blocks": 2, "min_block_s": 0.02, "margin": 1.3,
                   "gap_s": [0.0, 0.01], "gpu_rise_discard_s": 0.0, "min_order": trials["min_order"],
                   "verify_cases": trials["verify_cases"]},
        **shared,
    }
    path = configs / "tiny-run.toml"
    path.write_text(RECIPES + run_w1.toml(settings), encoding="utf-8")
    return path


def run_step(step, root):
    """run_queue.run_step with the clock counters of the trial tests."""
    seed = ["--seed", step["seed"]] if step["seed"] is not None else []
    done = run_script(f"{step['script']}.py", "--config", root / step["config"], "--root", root, *seed,
                      prefix=["-c", FAKE_COUNTER])
    if done.returncode and "FloatingPointError" not in done.stderr:
        raise AssertionError(f"{step}: {done.stderr}")
    return done.returncode, False


class ChoiceTest(unittest.TestCase):
    def test_recipe_is_the_cheapest_that_meets_the_target_or_else_the_most_accurate(self):
        tuned = {"a": (5.0, 0.004), "b": (3.0, 0.009), "c": (1.0, 0.02), "gone": (0.1, None)}
        self.assertEqual(run_w1.pick_recipe(tuned, 0.01, lambda joules: joules), "b")
        self.assertEqual(run_w1.pick_recipe(tuned, 0.001, lambda joules: joules), "a")
        self.assertIsNone(run_w1.pick_recipe({"gone": (0.1, None)}, 0.01, lambda joules: joules))

    def test_block_size_covers_every_held_out_row_and_lasts_long_enough(self):
        t = {"min_block_s": 5.0, "margin": 1.3}
        for per_query_s in (0.0004, 0.012, 0.25, 3.0):
            k = run_w1.block_size(per_query_s, t, 20)
            self.assertEqual(k % 20, 0)
            self.assertGreaterEqual(k * per_query_s, 6.5)
            self.assertTrue(k == 20 or (k - 20) * per_query_s < 6.5)

    def test_settings_give_the_approved_w1_order_and_configs_survive_a_round_trip(self):
        cfg = tomllib.loads((ROOT / "configs" / "w1-run.toml").read_text(encoding="utf-8"))
        self.assertEqual(cfg["recipes"][0], {"name": "start"})
        self.assertEqual(len(cfg["recipes"]), 8)
        tables = {k: v for k, v in cfg.items() if k != "recipes"}
        self.assertEqual(tomllib.loads(run_w1.toml(tables)), tables)


class WholeRunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = cls.root = make_root(Path(cls.enterClassContext(tempfile.TemporaryDirectory())).resolve())
        fake_powercap(root / "powercap", {"package-0": 0, "core": 0})
        cls.path = write_settings(root)
        (root / ".gitignore").write_text("/outputs/\n", encoding="utf-8")
        for args in (("init", "-q"), ("config", "user.name", "W1 Test"),
                     ("config", "user.email", "w1-test@example.invalid"), ("checkout", "-q", "-b", "records"),
                     ("add", "-A"), ("commit", "-q", "-m", "start")):
            git(root, *args)
        cls.enterClassContext(mock.patch.object(run_queue, "run_step", run_step))
        cls.enterClassContext(mock.patch.object(sys, "argv", ["run_w1.py", "--config", str(cls.path), "--root", str(root)]))
        run_w1.main()
        cls.records = records(root)

    def result(self, target):
        """analysis.json of the one analysis at this target."""
        [r] = [r for r in self.records if f"-analyze-{target}-" in r["config_path"]]
        return json.loads((self.root / "experiments" / "tiny-run" / r["run_id"] / "analysis.json").read_text("utf-8"))

    def test_every_step_ran_once_and_is_committed(self):
        kinds = collections.Counter((r["run_kind"], r["status"]) for r in self.records)
        self.assertEqual(kinds, {
            ("verification", "completed"): 1, ("reference", "completed"): 1, ("sweep", "completed"): 1,
            ("tuning", "completed"): 1, ("tuning", "failed"): 1, ("prediction", "completed"): 2,
            ("training", "completed"): 1, ("gate", "completed"): 6, ("trial", "completed"): 5,
            ("analysis", "completed"): 2,
        })
        self.assertFalse(any(r["config_path"].startswith("configs/tiny") and r["config_path"] not in
                             git(self.root, "ls-files").splitlines() for r in self.records))
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_a_second_call_runs_nothing_again(self):
        head = git(self.root, "rev-parse", "HEAD")
        with mock.patch.object(run_queue, "run_step", side_effect=AssertionError("a step ran again")):
            run_w1.main()
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), head)

    def test_loose_target_gives_an_outcome_with_every_cost_counted_once(self):
        [cell] = self.result(LOOSE)["cells"]
        by = {r["config_path"]: r for r in self.records if r["run_kind"] in ("tuning", "reference")}
        diverged = by["configs/tiny-run-tune-diverges.toml"]["measurement"]["run"]["energy_j"]["package-0"]
        validation = by["configs/tiny-run-reference.toml"]["phases"]["val_references"]["energy_j"]["package-0"]
        # The picked seed-0 run is an attempt, so only the diverged recipe is left in the search.
        self.assertAlmostEqual(cell["J"]["t_tune"], diverged + validation, delta=1e-9)
        self.assertAlmostEqual(cell["without_val_references"]["J"]["t_tune"], diverged, delta=1e-9)
        self.assertEqual(cell["J"]["p_pass"], 1.0)
        self.assertIn("outcome", cell["J"])

    def test_tight_target_is_missed_by_the_pinn_and_still_has_classical_trials(self):
        result = self.result(TIGHT)
        self.assertEqual([c["gate_missed"] for c in result["cells"]], [["pinn"]])
        self.assertEqual({(g["method"], g["passes"]) for g in result["gates"]}, {("pinn", False), ("classical", True)})
        trials = [r["method"] for r in self.records if r["run_kind"] == "trial"
                  and r["accuracy"]["target_relative_l2"] == TIGHT]
        self.assertEqual(trials, ["classical", "classical"])

    def test_the_cap_and_a_changed_research_plan_stop_the_run(self):
        study = run_w1.Study(self.path, self.root)
        study.check_limits("next", 60.0)
        with self.assertRaisesRegex(SystemExit, "the cap is reached"):
            study.check_limits("next", 3600.0)
        changed = [{**r, "protocol": {**r["protocol"], "commit": str(i)}} for i, r in enumerate(self.records)]
        with mock.patch.object(run_queue, "records", return_value=changed):
            with self.assertRaisesRegex(SystemExit, "research plan changed"):
                study.check_limits("next", 0.0)


if __name__ == "__main__":
    unittest.main()
