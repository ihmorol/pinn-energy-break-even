"""Tests for scripts/run_w1_queries.py and sweep_pinn.py: the whole rerun on a tiny W0 case after a tiny first run.

The counters are fake, so this checks the order, the choices and the bookkeeping, not accuracy or energy.
"""

import collections
import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

from test_measure import ROOT, fake_powercap, make_root, records
from test_run_queue import git
from test_run_w1 import LOOSE, TIGHT, run_step, write_settings

sys.path.insert(0, str(ROOT / "scripts"))
import run_queue  # noqa: E402
import run_w1  # noqa: E402
import run_w1_queries  # noqa: E402
import sweep_pinn  # noqa: E402


def write_query_settings(root):
    """configs/tiny-queries.toml from the settings of the tiny first run and the W1 rerun; returns its path."""
    first = tomllib.loads((root / "configs" / "tiny-run.toml").read_text(encoding="utf-8"))
    w1 = tomllib.loads((ROOT / "configs" / "w1-queries.toml").read_text(encoding="utf-8"))
    settings = {
        "first_run": {"settings": "configs/tiny-run.toml"},
        "sources": {k: first["sources"][k] for k in ("verify", "sweep", "analyze")},
        **{k: first[k] for k in ("cap", "backup", "protocol", "pinn", "gate", "problem", "params", "grid_out")},
        "measure": {**first["measure"], "quiet_w": {"package-0": 5.0}, "quiet_window_s": 0.01, "quiet_wait_s": 0.1},
        "sweep": {"n_cells": [[1, 1, 11], [1, 1, 22]], "methods": ["lu", "cg_lu"], "rtol": [1e-3], "min_window_s": 0.01,
                  "energy_counters": ["package-0"], "safety": 0.9},
        "classical": w1["classical"],
        "pinn_sweep": {**w1["pinn_sweep"], "query_cells": [[1, 1, 44], [1, 1, 11], [1, 1, 22]], "n_timed": 2,
                       "min_window_s": 0.01},
        "trials": first["trials"],
    }
    path = root / "configs" / "tiny-queries.toml"
    path.write_text(run_w1.toml(settings) + "".join(
        f'\n[[variants]]\nname = "{v["name"]}"\nstart = "{v["start"]}"\n' for v in w1["variants"]), encoding="utf-8")
    return path


def call(module_main, path, root, step=run_step):
    with mock.patch.object(sys, "argv", ["x", "--config", str(path), "--root", str(root)]), \
            mock.patch.object(run_queue, "run_step", step):
        module_main()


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


class WholeRerunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = cls.root = make_root(Path(cls.enterClassContext(tempfile.TemporaryDirectory())).resolve())
        fake_powercap(root / "powercap", {"package-0": 0, "core": 0})
        first = write_settings(root)
        text = first.read_text(encoding="utf-8").replace("push = true", "push = false")
        first.write_text(text, encoding="utf-8")
        cls.path = write_query_settings(root)
        (root / ".gitignore").write_text("/outputs/\n", encoding="utf-8")
        for args in (("init", "-q"), ("config", "user.name", "W1 Test"),
                     ("config", "user.email", "w1-test@example.invalid"), ("checkout", "-q", "-b", "records"),
                     ("add", "-A"), ("commit", "-q", "-m", "start")):
            git(root, *args)
        call(run_w1.main, first, root)
        cls.before = {r["run_id"] for r in records(root)}
        call(lambda: run_w1.main(run_w1_queries.run_queries, "test"), cls.path, root)
        cls.records = [r for r in records(root) if r["run_id"] not in cls.before]

    def config(self, record):
        return tomllib.loads((self.root / record["config_path"]).read_text(encoding="utf-8"))

    def result(self, record):
        [artifact] = record["raw_artifacts"]
        return json.loads((self.root / artifact["path"]).read_text(encoding="utf-8"))

    def test_nothing_is_trained_and_every_step_completes(self):
        kinds = collections.Counter(r["run_kind"] for r in self.records)
        self.assertEqual({r["status"] for r in self.records}, {"completed"})
        self.assertFalse(kinds.keys() & {"tuning", "training", "reference", "prediction"})
        # Two classical variants and one PINN device.
        self.assertEqual(kinds["sweep"], 3)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_both_methods_use_the_same_fill_and_a_grid_from_their_sweep(self):
        for r in self.records:
            if r["run_kind"] == "trial":
                table = self.config(r)["pinn" if r["method"] == "pinn" else "classical"]
                self.assertIn(table["query_fill" if r["method"] == "pinn" else "fill"], ("smooth", "smooth_z"))
        [sweep] = [self.result(r) for r in self.records if r["run_kind"] == "sweep" and r["method"] == "pinn"]
        # Only the two smallest passing grids are timed, and the choice is one of them.
        timed = [c for c in sweep["candidates"] if c["per_query"]]
        self.assertEqual({tuple(c["query_cells"]) for c in timed}, {(1, 1, 11), (1, 1, 22)})
        for pick in sweep["chosen"].values():
            self.assertTrue(all(sweep["candidates"][i]["per_query"] for i in pick.values()))

    def test_the_trials_of_a_target_run_there_and_back(self):
        for target in (LOOSE, TIGHT):
            steps = [Path(r["config_path"]).stem.split("-group-1-")[1] for r in self.records
                     if r["run_kind"] == "trial" and r["accuracy"]["target_relative_l2"] == target]
            half = len(steps) // 2
            self.assertEqual([s.removesuffix("-1") for s in steps[:half]],
                             [s.removesuffix("-2") for s in steps[half:]][::-1])
            self.assertEqual({s.split("-")[0] for s in steps}, {"solver", "stored", "pinn"})

    def test_each_analysis_charges_the_first_training_and_the_sweeps_of_both_methods(self):
        analyses = [r for r in self.records if r["run_kind"] == "analysis"]
        read = collections.Counter()
        spent = {r["run_id"]: r["measurement"]["run"]["energy_j"] for r in records(self.root)}
        for r in analyses:
            a = self.config(r)["analysis"]
            [cell] = self.result(r)["cells"]
            read[cell["target"], a["setup_sweeps"]["classical"][0]] += len(a["read_units"])
            self.assertTrue(all(Path(p).stem in self.before for p in a["attempts"]))
            pinn_sweeps = sum(spent[Path(p).stem]["package-0"] for p in a["setup_sweeps"]["pinn"])
            [classical_sweep] = a["setup_sweeps"]["classical"]
            self.assertAlmostEqual(cell["J"]["t_tune"] - cell["without_sweeps"]["J"]["t_tune"], pinn_sweeps, delta=1e-9)
            self.assertAlmostEqual(cell["J"]["s_c"] - cell["without_sweeps"]["J"]["s_c"],
                                   spent[Path(classical_sweep).stem]["package-0"], delta=1e-9)
            self.assertLess(cell["attempts_only"]["J"]["s_p"], cell["without_sweeps"]["J"]["s_p"])
        # J and s are each read once per target and classical variant.
        self.assertEqual(len(read), 4)
        self.assertEqual(set(read.values()), {2})

    def test_a_second_call_runs_nothing_again(self):
        head = git(self.root, "rev-parse", "HEAD")
        call(lambda: run_w1.main(run_w1_queries.run_queries, "test"), self.path, self.root,
             mock.Mock(side_effect=AssertionError("a step ran again")))
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), head)

    def test_a_missing_first_run_is_named(self):
        study = run_w1.Study(self.path, self.root)
        with self.assertRaisesRegex(SystemExit, "no analysis at 0.5"):
            run_w1_queries.first_run(study, 0.5)


if __name__ == "__main__":
    unittest.main()
