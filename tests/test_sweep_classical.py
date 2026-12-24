"""Tests for scripts/sweep_classical.py, run as a subprocess on configs/w0-sweep.toml in a temporary root."""

import itertools
import json
import tempfile
import tomllib
import unittest

import numpy as np

from pinn_energy_break_even import problems
from test_make_reference import ScriptChecks, artifacts, load_script, run, script_root
from test_measure import records

REFERENCES = ('"outputs/20261209T161042Z-make-reference/references.npz"', '"refs/val-only.npz"')
# A target no setting reaches, so its choice is None.
TARGETS = ("targets = [1.0e-2, 1.0e-3]", "targets = [1.0e-2, 1.0e-3, 1.0e-9]")


def sweep_root(folder, changes=()):
    """Root with the sweep config and a parameter file that holds the validation set only, from w0_exact."""
    root, config = script_root(folder, "w0-sweep.toml", [REFERENCES, TARGETS, *changes])
    cfg = tomllib.loads(config.read_text(encoding="utf-8"))
    problem = problems.load_problem(cfg)
    G = problems.output_grid(cfg, problem)
    val = problems.parameter_sets(cfg)["val"]
    (root / "refs").mkdir()
    np.savez(
        root / "refs" / "val-only.npz",
        val_h=val, val_rise_k=np.array([problems.w0_exact(G[:, 2], h, problem) for h in val]), coords_m=G,
    )
    return root, config, cfg


class SweepClassicalTest(ScriptChecks, unittest.TestCase):
    script, config_name, tag = "sweep_classical", "w0-sweep.toml", "sweep-classical"
    failing_change = REFERENCES[0], '"refs/missing.npz"'

    @classmethod
    def setUpClass(cls):
        cls.root, config, cls.cfg = sweep_root(cls.enterClassContext(tempfile.TemporaryDirectory()))
        cls.done = run(cls.script, "--config", config, "--root", cls.root)

    def setUp(self):
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        [self.record] = records(self.root)
        self.sweep = json.loads(artifacts(self, self.root, self.record)["sweep.json"].read_text(encoding="utf-8"))

    def test_runs_from_a_validation_only_parameter_file(self):
        with np.load(self.root / "refs" / "val-only.npz") as f:
            self.assertEqual(set(f.files), {"val_h", "val_rise_k", "coords_m"})
        self.assertEqual((self.record["status"], self.record["run_kind"]), ("completed", "sweep"))
        self.assertEqual(self.record["accuracy"]["reference_path"], "refs/val-only.npz")

    def test_every_candidate_is_listed_failing_ones_included(self):
        s, g = self.cfg["sweep"], self.cfg["gate"]
        expected = []
        for n in s["n_cells"]:
            expected += [(n, "lu", None, None)]
            expected += [(n, "cg_amg", reuse, rtol) for reuse, rtol in itertools.product(s["amg_reuse"], s["rtol"])]
            expected += [(n, "cg_ilu", None, rtol) for rtol in s["rtol"]]
        candidates = self.sweep["candidates"]
        self.assertEqual([(c["n_cells"], c["method"], c["amg_reuse"], c["rtol"]) for c in candidates], expected)
        self.assertTrue(any(not c["passes"]["0.001"] for c in candidates))
        for c in candidates:
            self.assertIsNone(c["failure"])
            self.assertEqual(len(c["errors"]), self.cfg["params"]["n_val"])
            self.assertEqual(c["passes"], {repr(t): max(c["errors"]) <= t for t in g["targets"]})
            self.assertEqual(set(c["setup"]["energy_j"]), {"package-0", "core"})
            self.assertEqual(set(c["per_query"]["energy_j"]), {"package-0", "core"})
            self.assertEqual(set(c["phases_s"]), {"assembly", "setup", "weights", "system", "solve", "interpolation"})
            self.assertEqual(len(c["iterations"]), self.cfg["params"]["n_val"])
            self.assertEqual(c["method"] == "lu", set(c["iterations"]) == {0})
            # Without [sweep] min_window_s each window holds one pass over the validation set.
            self.assertEqual(c["rounds"], 1)
        self.assertEqual(self.record["accuracy"]["acceptance_rule"], "worst")
        # Without [sweep] max_cells the sweep skips nothing and sweep.json keeps its earlier keys.
        self.assertEqual(set(self.sweep), {"candidates", "chosen"})

    def test_picks_the_cheapest_passing_setting(self):
        candidates, chosen = self.sweep["candidates"], self.sweep["chosen"]
        self.assertEqual(set(chosen), {"0.01", "0.001", "1e-09"})
        self.assertEqual(chosen["1e-09"], {"by_energy": None, "by_runtime": None})
        for target, pick in chosen.items():
            passing = [i for i, c in enumerate(candidates) if c["passes"][target]]
            if not passing:
                continue
            # The fake counters never move, so all energies tie and the tie rule picks the first passing setting.
            self.assertEqual(pick["by_energy"], passing[0])
            runtime = [(candidates[i]["per_query"]["elapsed_s"], candidates[i]["setup"]["elapsed_s"], i) for i in passing]
            self.assertEqual(pick["by_runtime"], min(runtime)[2])
        # The 11- and 22-cell grids miss 1e-3 on W0, so the choice is on the 44-cell grid.
        self.assertEqual(candidates[chosen["0.001"]["by_energy"]]["n_cells"], [1, 1, 44])
        self.assertIn("by energy", self.record["notes"])

    def test_cg_at_its_iteration_cap_is_a_failing_candidate(self):
        # One CG iteration is too few for AMG at either rtol on W0, while lu needs none.
        changes = [
            ('methods = ["lu", "cg_amg", "cg_ilu"]', 'methods = ["lu", "cg_amg"]'),
            ("maxiter = 1000", "maxiter = 1"),
            # A failing setting still stops at its first capped solve when windows have a minimum length.
            ('energy_counter = "package-0"', 'energy_counter = "package-0"\nmin_window_s = 0.05'),
        ]
        root, config, cfg = sweep_root(self.enterContext(tempfile.TemporaryDirectory()), changes)
        done = run(self.script, "--config", config, "--root", root)
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(root)
        self.assertEqual(record["status"], "completed")
        sweep = json.loads(artifacts(self, root, record)["sweep.json"].read_text(encoding="utf-8"))
        candidates = sweep["candidates"]
        targets = [repr(t) for t in cfg["gate"]["targets"]]
        for c in candidates:
            if c["method"] == "lu":
                self.assertIsNone(c["failure"])
                self.assertGreater(c["rounds"], 1)
                continue
            self.assertIn("at its cap", c["failure"])
            self.assertEqual((c["rounds"], c["iterations"]), (1, [1]))
            self.assertIsNone(c["errors"])
            self.assertEqual(c["passes"], dict.fromkeys(targets, False))
            self.assertEqual(c["iterations"][-1], 1)
        # Only lu on the 44-cell grid passes 1e-3, so both choices are that candidate.
        [chosen] = [i for i, c in enumerate(candidates) if c["method"] == "lu" and c["n_cells"] == [1, 1, 44]]
        self.assertEqual(sweep["chosen"]["0.001"], {"by_energy": chosen, "by_runtime": chosen})

    def test_a_margin_keeps_settings_that_only_just_pass_from_being_chosen(self):
        worst = [max(c["errors"]) for c in self.sweep["candidates"]]
        passing = [e for e in worst if e <= 1.0e-3]
        # A margin just below the best passing error leaves no setting for this target.
        changes = [('energy_counter = "package-0"',
                    f'energy_counters = ["package-0", "core"]\nsafety = {0.99 * min(passing) / 1.0e-3}')]
        root, config, _ = sweep_root(self.enterContext(tempfile.TemporaryDirectory()), changes)
        done = run(self.script, "--config", config, "--root", root)
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(root)
        sweep = json.loads(artifacts(self, root, record)["sweep.json"].read_text(encoding="utf-8"))
        self.assertEqual(sweep["chosen"]["0.001"], {"by_energy": None, "by_runtime": None})
        self.assertIn("package-0 + core", record["notes"])

    def test_max_cells_skips_a_method_on_larger_grids_and_lists_it(self):
        changes = [
            ('methods = ["lu", "cg_amg", "cg_ilu"]', 'methods = ["lu", "cg_amg"]'),
            ('energy_counter = "package-0"', 'energy_counter = "package-0"\nmax_cells = { lu = 22 }'),
        ]
        root, config, cfg = sweep_root(self.enterContext(tempfile.TemporaryDirectory()), changes)
        done = run(self.script, "--config", config, "--root", root)
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(root)
        sweep = json.loads(artifacts(self, root, record)["sweep.json"].read_text(encoding="utf-8"))
        s = cfg["sweep"]
        reuses = list(itertools.product(s["amg_reuse"], s["rtol"]))
        expected = []
        for n in s["n_cells"]:
            expected += [(n, "lu", None, None)] if n[2] <= 22 else []
            expected += [(n, "cg_amg", reuse, rtol) for reuse, rtol in reuses]
        self.assertEqual([(c["n_cells"], c["method"], c["amg_reuse"], c["rtol"]) for c in sweep["candidates"]], expected)
        # LU on the 44-cell grid is not run, so it is listed with its reason and cannot be chosen.
        self.assertEqual(sweep["skipped"], [{
            "n_cells": [1, 1, 44], "method": "lu", "amg_reuse": None, "rtol": None,
            "reason": "44 cells is above [sweep] max_cells.lu = 22",
        }])
        [amg] = [i for i, c in enumerate(sweep["candidates"]) if c["n_cells"] == [1, 1, 44] and c["method"] == "cg_amg"
                 and c["amg_reuse"] == "fixed" and c["rtol"] == 1e-6]
        self.assertTrue(sweep["candidates"][amg]["passes"]["0.001"])
        # Only the 44-cell grid passes 1e-3 on W0, so the choice moves from LU to CG there.
        self.assertEqual(sweep["candidates"][sweep["chosen"]["0.001"]["by_energy"]]["n_cells"], [1, 1, 44])
        self.assertEqual(sweep["candidates"][sweep["chosen"]["0.001"]["by_energy"]]["method"], "cg_amg")
        self.assertIn("1 settings skipped by [sweep] max_cells", record["notes"])

    def test_bad_max_cells_fails_the_run(self):
        for table in ("{ gmres = 10 }", "{ lu = 0 }", "{ lu = 2.5 }", "{ lu = true }"):
            with self.subTest(table=table):
                change = ('energy_counter = "package-0"', f'energy_counter = "package-0"\nmax_cells = {table}')
                root, config, _ = sweep_root(self.enterContext(tempfile.TemporaryDirectory()), [change])
                done = run(self.script, "--config", config, "--root", root)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("max_cells", done.stderr)
                [record] = records(root)
                self.assertEqual(record["status"], "failed")

    def test_choose_ranks_by_per_query_then_setup_then_order(self):
        choose = load_script("sweep_classical").choose

        def cand(passes, per_query_s, setup_s):
            return {"passes": {"0.1": passes}, "per_query": {"elapsed_s": per_query_s}, "setup": {"elapsed_s": setup_s}}

        def cost(window):
            return window["elapsed_s"]

        candidates = [cand(False, 0.1, 0.0), cand(True, 2.0, 0.0), cand(True, 1.0, 5.0), cand(True, 1.0, 3.0)]
        self.assertEqual(choose(candidates, "0.1", cost), 3)
        self.assertEqual(choose(candidates + [cand(True, 1.0, 3.0)], "0.1", cost), 3)
        self.assertIsNone(choose(candidates[:1], "0.1", cost))

    def test_min_window_repeats_passes_and_the_lower_quantile_judges(self):
        min_window_s = 0.2
        changes = [
            ('methods = ["lu", "cg_amg", "cg_ilu"]', 'methods = ["lu"]'),
            ('rule = "worst"', 'rule = "quantile"\nquantile = 0.95\nquantile_method = "lower"'),
            ('energy_counter = "package-0"', f'energy_counter = "package-0"\nmin_window_s = {min_window_s}'),
        ]
        root, config, cfg = sweep_root(self.enterContext(tempfile.TemporaryDirectory()), changes)
        done = run(self.script, "--config", config, "--root", root)
        self.assertEqual(done.returncode, 0, done.stderr)
        [record] = records(root)
        self.assertEqual(record["accuracy"]["acceptance_rule"], "quantile 0.95, lower")
        sweep = json.loads(artifacts(self, root, record)["sweep.json"].read_text(encoding="utf-8"))
        n_val = cfg["params"]["n_val"]
        one_pass = {tuple(c["n_cells"]): c for c in self.sweep["candidates"] if c["method"] == "lu"}
        self.assertEqual([tuple(c["n_cells"]) for c in sweep["candidates"]], list(one_pass))
        for c in sweep["candidates"]:
            with self.subTest(n_cells=c["n_cells"]):
                # A W0 pass takes a few ms, so a 0.2 s window holds many passes.
                self.assertGreater(c["rounds"], 1)
                self.assertEqual(c["iterations"], [0] * n_val)
                # The per-query cost divides the whole window by every query of every pass.
                window_s = c["per_query"]["elapsed_s"] * c["rounds"] * n_val
                self.assertGreaterEqual(window_s, min_window_s * (1 - 1e-9))
                self.assertLess(window_s, 2 * min_window_s)
                # The errors come from the first pass, so they match the one-pass sweep.
                np.testing.assert_allclose(c["errors"], one_pass[tuple(c["n_cells"])]["errors"], rtol=1e-12)
                # With 8 validation errors the lower 0.95 quantile is the second largest.
                second = sorted(c["errors"])[-2]
                self.assertEqual(c["passes"], {repr(t): second <= t for t in cfg["gate"]["targets"]})


if __name__ == "__main__":
    unittest.main()
