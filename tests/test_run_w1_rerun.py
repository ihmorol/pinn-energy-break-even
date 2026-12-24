"""Tests for scripts/run_w1_rerun.py and sweep_pinn.py: the whole rerun on a tiny W0 case with fake counters.

The counters are fake, so this checks the order, the choices and the bookkeeping, not accuracy or energy. At the loose
target the first recipe diverges and the second one is good enough. At the tight one no recipe is, so the better one of
the two is used.
"""

import collections
import json
import math
import sys
import tempfile
import tomllib
import types
import unittest
from pathlib import Path
from unittest import mock

from test_analyze import record
from test_measure import ROOT, fake_powercap, make_root, records
from test_run_queue import git
from test_run_w1 import LOOSE, TIGHT, run_step, write_settings

sys.path.insert(0, str(ROOT / "scripts"))
import run_queue  # noqa: E402
import run_w1  # noqa: E402
import run_w1_rerun  # noqa: E402
import sweep_pinn  # noqa: E402

W1 = tomllib.loads((ROOT / "configs" / "w1-rerun.toml").read_text(encoding="utf-8"))
RECIPES = """
[search]
seed = 0
full = [1]
stop = 0.7
good = 0.85

[search.order]
"1.0" = ["diverges", "start"]
"0.02" = ["start", "longer"]

[[recipes]]
name = "start"

[[recipes]]
name = "diverges"
train = { lr = 1e200 }

[[recipes]]
name = "longer"
train = { adam_steps = 40 }
"""


def write_rerun_settings(root):
    """configs/tiny-rerun.toml from the settings of the tiny first run and of the W1 rerun; returns its path."""
    first = tomllib.loads(write_settings(root).read_text(encoding="utf-8"))
    (root / "earlier.json").write_text(json.dumps(record("old", "tuning", run=(1000.0, 100.0))), encoding="utf-8")
    settings = {
        "earlier": {"search": ["earlier.json"]},
        **{k: first[k] for k in ("sources", "cap", "backup", "protocol", "pinn", "gate", "problem", "params", "grid_out")},
        "measure": {**first["measure"], "quiet_w": {"package-0": 5.0}, "quiet_window_s": 0.01, "quiet_wait_s": 0.1},
        "train": {**first["train"], "stop_checks": 2, "keep_best": True},
        "reference_solver": W1["reference_solver"],
        "predict": {**first["predict"], "variant": "transform"},
        "sweep": {"n_cells": [[1, 1, 11], [1, 1, 22]], "methods": ["lu", "cg_lu"], "rtol": [1e-3], "min_window_s": 0.01,
                  "max_cells": {"lu": 1500, "cg_lu": 20000},
                  "energy_counters": ["package-0"], "safety": 0.9},
        "classical": {**W1["classical"], "amg_kind": "smoothed_aggregation", "amg_cycle": "V", "maxiter": 1000},
        "pinn_sweep": {**W1["pinn_sweep"], "query_cells": [[1, 1, 44], [1, 1, 11], [1, 1, 22]], "n_timed": 2,
                       "min_window_s": 0.01},
        "trials": first["trials"],
    }
    path = root / "configs" / "tiny-rerun.toml"
    variants = "".join("\n[[variants]]\n" + "".join(f"{k} = {run_w1.toml_value(v)}\n" for k, v in x.items())
                       for x in ({**x, "n_cells": [[1, 1, 44]]} if "n_cells" in x else x for x in W1["variants"]))
    path.write_text(run_w1.toml(settings) + RECIPES + variants, encoding="utf-8")
    return path


def call(path, root, step=run_step):
    with mock.patch.object(sys, "argv", ["x", "--config", str(path), "--root", str(root)]), \
            mock.patch.object(run_queue, "run_step", step):
        run_w1.main(run_w1_rerun.run_rerun, "test")


class ToTimeTest(unittest.TestCase):
    def test_times_the_smallest_passing_grids_with_their_better_fill(self):
        def c(cells, fill, error, passes=True, where="host", target=0.01):
            return {"target": target, "query_cells": cells, "query_fill": fill, "fill_on": where, "errors": [error, 0.0],
                    "passes": passes}

        candidates = [
            c([9, 9, 9], "smooth", 1e-4), c([2, 2, 2], "smooth", 0.5, passes=False), c([3, 3, 3], "smooth", 8e-3),
            c([3, 3, 3], "smooth_z", 7e-3), c([4, 4, 4], "smooth", 5e-3), c([5, 5, 5], "smooth", 4e-3),
            c([3, 3, 3], "smooth", 8e-3, where="device"), c([9, 9, 9], "smooth", 9e-4, target=0.001),
        ]
        self.assertEqual(sorted(sweep_pinn.to_time(candidates, 2)), [3, 4, 6, 7])


class SettingsTest(unittest.TestCase):
    def test_each_recipe_gets_the_stop_rule_of_its_target(self):
        for target in W1["gate"]["targets"]:
            recipes = run_w1_rerun.recipes_of(W1, target, "refs.npz")
            self.assertEqual(list(recipes), W1["search"]["order"][repr(target)])
            for tables in recipes.values():
                self.assertEqual(tables["train"]["stop_error"], W1["search"]["stop"] * target)
                self.assertTrue(tables["train"]["keep_best"])
        # The margins must leave room for each other: stop below good, and good below what the query sweep asks for.
        self.assertLess(W1["search"]["stop"], W1["search"]["good"])
        self.assertLess(W1["search"]["good"], W1["pinn_sweep"]["safety"])
        self.assertEqual(W1["sweep"]["safety"], W1["pinn_sweep"]["safety"])

    def test_each_step_of_the_ladder_removes_one_weakness_of_the_solver(self):
        fine, matched, solver, stored, direct = W1["variants"]
        self.assertEqual([v["name"] for v in W1["variants"]], ["fine", "matched", "solver", "stored", "transform"])
        self.assertEqual([v.get("rebuild", False) for v in W1["variants"]], [True, True, False, False, False])
        # Only the first step has a grid of its own, and it is far finer than any grid that the others may choose.
        self.assertEqual([v["name"] for v in W1["variants"] if "n_cells" in v], ["fine"])
        self.assertGreater(math.prod(fine["n_cells"][0]), 20 * max(math.prod(n) for n in W1["sweep"]["n_cells"]))
        self.assertEqual({v["start"] for v in (fine, matched, solver)}, {"mean"})
        self.assertEqual((stored["start"], direct["methods"]), ("stored", ["transform"]))
        self.assertEqual(W1["predict"]["variant"], "transform")

    def test_the_short_check_covers_both_devices_of_the_trials(self):
        made, sweep = [], {"candidates": [{"n_cells": [5, 5, 11]}], "chosen": {"0.01": {"by_runtime": 0}}}
        study = types.SimpleNamespace(
            cfg=W1, counters=["package-0", "gpu-0"], energy=lambda window: 1.0, tables=lambda kind, **tables: tables,
            record_path=lambda record: record, step=lambda name, script, tables: made.append((name, tables)) or name)
        classical = {v["name"]: ({"accuracy": {"errors_path": v["name"]}}, sweep, {}) for v in W1["variants"]}
        references = {"phases": {"val_references": {"elapsed_s": 5.0}}, "accuracy": {"reference_path": "refs.npz"}}
        run_w1_rerun.predict(study, 0.01, run_w1_rerun.recipes_of(W1, 0.01, "refs.npz"), classical, references)
        self.assertEqual([name for name, _ in made], ["predict-0.01-cuda", "predict-0.01-cpu"])
        gpu, cpu = (tables["predict"] for _, tables in made)
        # The trials use the cheaper device, so a check on the GPU alone could be left without a match.
        self.assertEqual((gpu["threads"], cpu["threads"]), (8, 1))
        self.assertNotIn("probe_record", gpu)
        self.assertEqual(cpu["probe_record"], "predict-0.01-cuda")
        for predict, device, where in ((gpu, "cuda", "device"), (cpu, "cpu", "host")):
            self.assertEqual({(r["pinn"]["device"], r["pinn"]["fill_on"]) for r in predict["recipes"]}, {(device, where)})
            self.assertEqual(list(predict["sweep_paths"]), [v["name"] for v in W1["variants"]])

    def test_a_slow_solver_gets_blocks_of_fewer_queries(self):
        t = W1["trials"]
        self.assertEqual(run_w1.block_size(4.0, t, 20), 3)
        self.assertEqual(run_w1.block_size(0.05, t, 20), 200)
        self.assertEqual(run_w1.block_size(4.0, {k: v for k, v in t.items() if k != "max_block_s"}, 20), 20)


class WholeRerunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = cls.root = make_root(Path(cls.enterClassContext(tempfile.TemporaryDirectory())).resolve())
        fake_powercap(root / "powercap", {"package-0": 0, "core": 0})
        cls.path = write_rerun_settings(root)
        (root / ".gitignore").write_text("/outputs/\n", encoding="utf-8")
        for args in (("init", "-q"), ("config", "user.name", "W1 Test"),
                     ("config", "user.email", "w1-test@example.invalid"), ("checkout", "-q", "-b", "records"),
                     ("add", "-A"), ("commit", "-q", "-m", "start")):
            git(root, *args)
        remote = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        git(remote, "init", "-q", "--bare")
        git(root, "remote", "add", "origin", str(remote))
        call(cls.path, root)
        cls.records = records(root)

    def config(self, r):
        return tomllib.loads((self.root / r["config_path"]).read_text(encoding="utf-8"))

    def result(self, r):
        [artifact] = r["raw_artifacts"]
        return json.loads((self.root / artifact["path"]).read_text(encoding="utf-8"))

    def steps(self, *kinds):
        return [Path(r["config_path"]).stem.removeprefix("tiny-rerun-") + (f"/{r['training_seed']}" if r["training_seed"]
                is not None else "") for r in self.records if r["run_kind"] in kinds]

    def test_recipes_run_in_order_and_stop_at_the_first_that_is_good_enough(self):
        ran = self.steps("tuning", "training")
        self.assertEqual(ran[:3], ["tune-1.0-diverges/0", "tune-1.0-start/0", "train-1.0-start/1"])
        self.assertEqual(ran[3:5], ["tune-0.02-start/0", "tune-0.02-longer/0"])
        self.assertRegex(ran[5], r"^train-0\.02-(start|longer)/1$")
        self.assertEqual(len(ran), 6)
        failed = [r["training"]["stop_reason"] for r in self.records if r["status"] != "completed"]
        self.assertEqual(failed, ["diverged"])

    def test_the_prediction_comes_before_any_training_and_uses_the_grid_of_the_direct_solver(self):
        kinds = [r["run_kind"] for r in self.records]
        self.assertLess(max(i for i, k in enumerate(kinds) if k == "prediction"), kinds.index("tuning"))
        [direct] = [x for x in self.records if "sweep-transform" in x["config_path"]]
        for target in (LOOSE, TIGHT):
            [made] = [r for r in self.records
                      if r["run_kind"] == "prediction" and f"-predict-{target}-" in r["config_path"]]
            predict, swept = self.config(made)["predict"], self.result(direct)
            for name, path in predict["sweep_paths"].items():
                self.assertIn(f"sweep-{name}", next(x["config_path"] for x in self.records if x["run_id"] in path))
            self.assertEqual({r["solver"] for r in self.result(made)["rows"]}, {v["name"] for v in W1["variants"]})
            cells = swept["candidates"][swept["chosen"][repr(target)]["by_runtime"]]["n_cells"]
            self.assertEqual({tuple(x["pinn"]["query_cells"]) for x in predict["recipes"]}, {tuple(cells)})

    def test_every_variant_is_measured_with_the_pinn_there_and_back(self):
        for target in (LOOSE, TIGHT):
            steps = [Path(r["config_path"]).stem.split("-group-1-")[1] for r in self.records
                     if r["run_kind"] == "trial" and r["accuracy"]["target_relative_l2"] == target]
            half = len(steps) // 2
            self.assertEqual([s.removesuffix("-1") for s in steps[:half]],
                             [s.removesuffix("-2") for s in steps[half:]][::-1])
            self.assertEqual({s.split("-")[0] for s in steps}, {"fine", "matched", "solver", "stored", "transform", "pinn"})

    def test_a_target_pays_for_its_own_search_and_the_sweeps_stay_beside_the_headline(self):
        spent = {r["run_id"]: r["measurement"]["run"]["energy_j"] for r in self.records}
        read = collections.Counter()
        for r in self.records:
            if r["run_kind"] != "analysis":
                continue
            a, [cell] = self.config(r)["analysis"], self.result(r)["cells"]
            target = cell["target"]
            read[target, a["setup_sweeps"]["classical"][0]] += len(a["read_units"])
            tuned = [x for x in self.records if x["run_kind"] == "tuning" and f"-tune-{target}-" in x["config_path"]]
            others = sum(x["measurement"]["run"]["energy_j"]["package-0"] for x in tuned
                         if x["run_id"] not in {Path(p).stem for p in a["attempts"]})
            refs = next(x for x in self.records if x["run_kind"] == "reference")["phases"]["val_references"]["energy_j"]
            sweeps = sum(spent[Path(p).stem]["package-0"] for p in a["setup_sweeps"]["pinn"])
            self.assertAlmostEqual(cell["J"]["t_tune"], others + refs["package-0"], delta=1e-9)
            self.assertAlmostEqual(cell["with_sweeps"]["J"]["t_tune"], others + refs["package-0"] + sweeps, delta=1e-9)
            self.assertAlmostEqual(cell["with_earlier_search"]["J"]["t_tune"] - cell["J"]["t_tune"], 500.0, delta=1e-6)
            self.assertLess(cell["attempts_only"]["J"]["s_p"], cell["J"]["s_p"])
            self.assertIn("prediction_check", cell)
        # J and s are each read once per target and classical variant.
        self.assertEqual((len(read), set(read.values())), (10, {2}))

    def test_a_second_call_runs_nothing_again_and_missing_earlier_records_stop_the_run(self):
        head = git(self.root, "rev-parse", "HEAD")
        call(self.path, self.root, mock.Mock(side_effect=AssertionError("a step ran again")))
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), head)
        study = run_w1.Study(self.path, self.root)
        study.cfg["earlier"]["search"] = ["gone.json"]
        with self.assertRaisesRegex(SystemExit, "PR #81.*gone.json"):
            run_w1_rerun.run_rerun(study)


if __name__ == "__main__":
    unittest.main()
