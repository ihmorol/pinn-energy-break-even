"""Tests for problems.py on the W0 config and the W1-like fixture."""

import copy
import functools
import hashlib
import tomllib
import unittest
from pathlib import Path

import numpy as np
import sympy as sp

from pinn_energy_break_even import classical, problems

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


W0_CFG = read(ROOT / "configs" / "w0-problem.toml")
W1_CFG = read(ROOT / "tests" / "fixtures" / "w1-like.toml")


def total_power_w(problem):
    s = problem["sources"]
    return float(np.sum(s[:, 6] * np.prod(s[:, 1:6:2] - s[:, 0:6:2], axis=1)))


def slope(f, z0, z1):
    """f'(z0) from f at z0, the midpoint and z1; exact for a quadratic on [z0, z1]."""
    d = (z1 - z0) / 2
    return (-3 * f(z0) + 4 * f(z0 + d) - f(z1)) / (2 * d)


def sympy_w0(problem, h, z_values):
    """Independent W0 solution: one piece per region, six constants from SymPy in exact rationals."""
    z, c = sp.Symbol("z"), sp.symbols("c0:6")
    k = sp.Rational(problem["k_w_per_mk"][0])
    a, b, q = (sp.Rational(v) for v in problem["sources"][0, 4:7])
    length = sp.Rational(problem["size_m"][2])
    h_top, h_bot = (sp.Rational(v) for v in h)
    theta = [c[0] + c[1] * z, c[2] + c[3] * z - q * z**2 / (2 * k), c[4] + c[5] * z]
    dtheta = [sp.diff(t, z) for t in theta]
    equations = [
        (k * dtheta[0] - h_bot * theta[0]).subs(z, 0),
        (k * dtheta[2] + h_top * theta[2]).subs(z, length),
        (theta[0] - theta[1]).subs(z, a),
        (dtheta[0] - dtheta[1]).subs(z, a),
        (theta[1] - theta[2]).subs(z, b),
        (dtheta[1] - dtheta[2]).subs(z, b),
    ]
    constants = sp.solve(equations, c)
    pieces = [t.subs(constants) for t in theta]
    values = []
    for v in map(sp.Rational, z_values):
        region = 0 if v < a else (1 if v <= b else 2)
        values.append(float(pieces[region].subs(z, v)))
    return np.array(values)


class ConductivityTest(unittest.TestCase):
    def test_each_layer_gets_its_k_and_an_interface_point_takes_the_layer_above(self):
        problem = problems.load_problem(W1_CFG)
        z = problem["layer_z_m"]
        mid = (z[:-1] + z[1:]) / 2
        np.testing.assert_array_equal(problems.conductivity(mid, problem), [20.0, 1.0, 3.0])
        # The interfaces z = 0.10 mm and 0.15 mm belong to the layer above; the outer faces to their own layer.
        np.testing.assert_array_equal(problems.conductivity(z, problem), [20.0, 1.0, 3.0, 3.0])


class HeatSourceTest(unittest.TestCase):
    def setUp(self):
        self.problem = problems.load_problem(W1_CFG)

    def test_q_inside_each_source_and_zero_outside(self):
        points = np.array([
            [0.25e-3, 0.30e-3, 0.12e-3],  # inside source 1
            [0.123e-3, 0.205e-3, 0.10e-3],  # corner of source 1, boxes are closed
            [0.70e-3, 0.80e-3, 0.14e-3],  # inside source 2
            [0.50e-3, 0.50e-3, 0.12e-3],  # middle layer, between the sources
            [0.25e-3, 0.30e-3, 0.30e-3],  # above source 1, in the top layer
        ])
        np.testing.assert_array_equal(problems.heat_source(points, self.problem), [1.0e9, 1.0e9, 5.0e8, 0.0, 0.0])

    def test_cell_power_sums_to_total_power_on_aligned_grids(self):
        s = self.problem["sources"]
        edges = [
            np.unique(np.concatenate([np.linspace(0, length, 7), s[:, 2 * axis], s[:, 2 * axis + 1]]))
            for axis, length in enumerate(self.problem["size_m"])
        ]
        power = problems.source_cell_power(edges, self.problem)
        # Summing a few hundred cell powers rounds at about 1e-14 relative; 1e-12 leaves margin.
        self.assertAlmostEqual(power.sum() / total_power_w(self.problem), 1.0, delta=1e-12)
        # Each aligned cell is inside or outside a source, so its power is q at its centre times its volume.
        centres = [(e[1:] + e[:-1]) / 2 for e in edges]
        xyz = np.stack(np.meshgrid(*centres, indexing="ij"), axis=-1).reshape(-1, 3)
        volume = np.einsum("i,j,k->ijk", *(np.diff(e) for e in edges))
        expected = problems.heat_source(xyz, self.problem).reshape(volume.shape) * volume
        # Same product taken in a different order: a few rounding steps, so 1e-14 relative.
        np.testing.assert_allclose(power, expected, rtol=1e-14, atol=0)

    def test_cell_power_sums_to_total_power_on_misaligned_grids(self):
        rng = np.random.default_rng(17)
        for trial in range(5):
            edges = [
                np.sort(np.concatenate([[0.0, length], rng.uniform(0, length, n)]))
                for n, length in zip((9, 11, 13), self.problem["size_m"])
            ]
            with self.subTest(trial=trial):
                power = problems.source_cell_power(edges, self.problem)
                self.assertEqual(power.shape, (10, 12, 14))
                # Overlaps telescope to the source size up to rounding, about 1e-15 relative per cell.
                self.assertAlmostEqual(power.sum() / total_power_w(self.problem), 1.0, delta=1e-12)


class W0ExactTest(unittest.TestCase):
    def setUp(self):
        self.problem = problems.load_problem(W0_CFG)
        rng = np.random.default_rng(5)
        self.h_pairs = rng.uniform(*self.problem["h_box"].T, size=(5, 2))
        _, _, _, _, self.a, self.b, q = self.problem["sources"][0]
        self.flux_w_per_m2 = q * (self.b - self.a)

    def test_robin_conditions_and_flux_continuity(self):
        length = self.problem["size_m"][2]
        a, b = self.a, self.b
        for h in self.h_pairs:
            with self.subTest(h=h):
                f = functools.partial(problems.w0_exact, h=h, problem=self.problem)
                p_top, p_bot = problems.p_from_h(h, self.problem)
                k = self.problem["k_w_per_mk"][0]
                # Slopes come from three values of an exact quadratic, so only rounding remains,
                # about 1e-14 relative; 1e-12 leaves margin.
                self.assertLess(abs(f(0.0) - p_bot * slope(f, 0.0, a)) / f(0.0), 1e-12)
                self.assertLess(abs(f(length) + p_top * slope(f, length, b)) / f(length), 1e-12)
                for edge, below, above in ((a, 0.0, b), (b, a, length)):
                    jump = k * (slope(f, edge, below) - slope(f, edge, above))
                    self.assertLess(abs(jump) / self.flux_w_per_m2, 1e-12)

    def test_outflow_equals_input_power(self):
        length = self.problem["size_m"][2]
        area = self.problem["size_m"][0] * self.problem["size_m"][1]
        for h_top, h_bot in self.h_pairs:
            theta = problems.w0_exact(np.array([0.0, length]), (h_top, h_bot), self.problem)
            outflow_w = (h_bot * theta[0] + h_top * theta[1]) * area
            # A handful of float64 operations: rounding near 1e-15 relative.
            self.assertAlmostEqual(outflow_w / total_power_w(self.problem), 1.0, delta=1e-12)

    def test_matches_independent_sympy_solution(self):
        z = problems.output_grid(W0_CFG, self.problem)[:, 2]
        for h in self.h_pairs:
            with self.subTest(h=h):
                # SymPy works in exact rationals; the float64 formula rounds near 1e-15 relative.
                expected = sympy_w0(self.problem, h, z)
                np.testing.assert_allclose(problems.w0_exact(z, h, self.problem), expected, rtol=1e-12)

    def test_refuses_a_problem_with_several_layers(self):
        with self.assertRaisesRegex(ValueError, "W1-like fixture"):
            problems.w0_exact(np.zeros(1), (500.0, 500.0), problems.load_problem(W1_CFG))


class ParameterSetsTest(unittest.TestCase):
    def setUp(self):
        self.sets = problems.parameter_sets(W0_CFG)

    def test_sets_are_disjoint_float64_and_inside_the_box(self):
        val, heldout = self.sets["val"], self.sets["heldout"]
        self.assertEqual(val.shape, (8, 2))
        self.assertEqual(heldout.shape, (20, 2))
        self.assertEqual((val.dtype, heldout.dtype), (np.float64, np.float64))
        self.assertFalse(np.any(np.all(val[:, None, :] == heldout[None, :, :], axis=2)))
        both = np.vstack([val, heldout])
        self.assertTrue(np.all((333.33 <= both) & (both <= 1000.0)))

    def test_heldout_contains_the_four_corners(self):
        heldout = {tuple(row) for row in self.sets["heldout"]}
        for corner in ((333.33, 333.33), (333.33, 1000.0), (1000.0, 333.33), (1000.0, 1000.0)):
            self.assertIn(corner, heldout)

    def test_same_seed_same_hash_and_other_seed_other_hash(self):
        again = problems.parameter_sets(copy.deepcopy(W0_CFG))
        self.assertEqual(again["val_sha256"], self.sets["val_sha256"])
        self.assertEqual(again["heldout_sha256"], self.sets["heldout_sha256"])
        for key in ("val", "heldout"):
            with self.subTest(key=key):
                cfg = copy.deepcopy(W0_CFG)
                cfg["params"][f"seed_{key}"] += 100
                self.assertNotEqual(problems.parameter_sets(cfg)[f"{key}_sha256"], self.sets[f"{key}_sha256"])

    def test_overlapping_sets_raise(self):
        cfg = copy.deepcopy(W0_CFG)
        cfg["params"]["seed_heldout"] = cfg["params"]["seed_val"]
        with self.assertRaisesRegex(ValueError, "both val and heldout"):
            problems.parameter_sets(cfg)

    def test_without_near_corner_points_the_w0_sets_keep_their_recorded_hash(self):
        # parameter_set_sha256 of experiments/records/20261209T172055Z-sweep-classical.json, made before the option.
        self.assertNotIn("val_near_corner_frac", W0_CFG["params"])
        both = hashlib.sha256((self.sets["val_sha256"] + self.sets["heldout_sha256"]).encode()).hexdigest()
        self.assertEqual(both, "b78084e058fe45ac6967ff7a6a0c0ee2595b83cc327773aad4fe5cd463055720")

    def test_near_corner_points_follow_the_sobol_rows(self):
        cfg = copy.deepcopy(W0_CFG)
        cfg["params"]["val_near_corner_frac"] = 0.05
        sets = problems.parameter_sets(cfg)
        n = W0_CFG["params"]["n_val"]
        self.assertEqual(sets["val"].shape, (n + 4, 2))
        np.testing.assert_array_equal(sets["val"][:n], self.sets["val"])
        np.testing.assert_array_equal(sets["heldout"], self.sets["heldout"])
        # 5% of the range 333.33 to 1000 in from each end: 366.6635 and 966.6665 W/(m² K).
        a, b = 333.33 + 0.05 * (1000.0 - 333.33), 1000.0 - 0.05 * (1000.0 - 333.33)
        np.testing.assert_allclose([a, b], [366.6635, 966.6665], rtol=0, atol=1e-9)
        np.testing.assert_allclose(sets["val"][n:], [[a, a], [a, b], [b, a], [b, b]], rtol=0, atol=1e-12)
        self.assertNotEqual(sets["val_sha256"], self.sets["val_sha256"])
        self.assertEqual(sets["heldout_sha256"], self.sets["heldout_sha256"])

    def test_near_corner_fraction_must_lie_inside_the_box(self):
        for frac in (0.0, 0.5, -0.1):
            cfg = copy.deepcopy(W0_CFG)
            cfg["params"]["val_near_corner_frac"] = frac
            with self.subTest(frac=frac), self.assertRaisesRegex(ValueError, "val_near_corner_frac"):
                problems.parameter_sets(cfg)


class LoadProblemTest(unittest.TestCase):
    def broken(self, change, reason):
        cfg = copy.deepcopy(W1_CFG)
        change(cfg["problem"])
        with self.assertRaisesRegex(ValueError, f"problem W1-like fixture: .*{reason}"):
            problems.load_problem(cfg)

    def test_fixture_loads(self):
        problem = problems.load_problem(W1_CFG)
        self.assertEqual(problem["sources"].shape, (2, 7))
        np.testing.assert_array_equal(problem["h_box"], [[333.33, 1000.0], [333.33, 1000.0]])

    def test_source_outside_the_chip_raises(self):
        self.broken(lambda p: p["sources"][1].__setitem__(1, 1.2e-3), "outside the chip")

    def test_empty_layer_raises(self):
        self.broken(lambda p: p["layer_z_m"].__setitem__(2, 0.10e-3), "no layer is empty")

    def test_decreasing_layer_z_raises(self):
        self.broken(lambda p: p["layer_z_m"].__setitem__(2, 0.05e-3), "increase strictly")

    def test_missing_key_raises(self):
        self.broken(lambda p: p.pop("k_w_per_mk"), "missing key 'k_w_per_mk'")

    def test_infinite_value_raises(self):
        self.broken(lambda p: p.__setitem__("t_amb_k", float("inf")), "NaN or infinite")


class PFromHTest(unittest.TestCase):
    def test_one_w_per_mk_over_1000_gives_one_millimetre(self):
        p = problems.p_from_h(np.array([[1000.0, 1000.0]]), {"k_w_per_mk": np.array([1.0])})
        # One correctly rounded division gives the float nearest 1e-3, so the match is exact.
        np.testing.assert_array_equal(p, [[1e-3, 1e-3]])

    def test_each_face_uses_the_layer_that_touches_it(self):
        problem = problems.load_problem(W1_CFG)
        p = problems.p_from_h(np.array([[400.0, 800.0]]), problem)
        np.testing.assert_array_equal(p, [[3.0 / 400.0, 20.0 / 800.0]])


class OutputGridTest(unittest.TestCase):
    def test_axes_include_both_faces_and_a_single_point_uses_the_mid_plane(self):
        problem = problems.load_problem(W1_CFG)
        grid = problems.output_grid(W1_CFG, problem).reshape(3, 4, 5, 3)
        np.testing.assert_array_equal(grid[:, 0, 0, 0], np.linspace(0, 1.0e-3, 3))
        np.testing.assert_array_equal(grid[0, :, 0, 1], np.linspace(0, 1.0e-3, 4))
        np.testing.assert_array_equal(grid[0, 0, :, 2], np.linspace(0, 0.55e-3, 5))
        w0 = problems.load_problem(W0_CFG)
        grid = problems.output_grid(W0_CFG, w0)
        self.assertEqual(grid.shape, (56, 3))
        np.testing.assert_array_equal(grid[:, :2], 0.5e-3)


class RecordHashesTest(unittest.TestCase):
    def test_each_hash_changes_only_with_its_own_table(self):
        cfg = tomllib.loads((ROOT / "configs" / "w0-problem.toml").read_text(encoding="utf-8"))
        base = problems.record_hashes(cfg)
        self.assertEqual(base, problems.record_hashes(copy.deepcopy(cfg)))
        changes = {
            "problem_sha256": ("problem", "t_amb_k", 300.0),
            "parameter_set_sha256": ("params", "seed_heldout", 3),
            "output_grid_sha256": ("grid_out", "n_xyz", [1, 1, 12]),
        }
        for key, (table, name, value) in changes.items():
            with self.subTest(changed=key):
                changed = copy.deepcopy(cfg)
                changed[table][name] = value
                new = problems.record_hashes(changed)
                self.assertEqual({k for k in base if base[k] != new[k]}, {key})


class LateralMeanTest(unittest.TestCase):
    def test_equals_the_exact_w0_solution(self):
        w0 = problems.load_problem(W0_CFG)
        z = problems.output_grid(W0_CFG, w0)[:, 2]
        for h in ((333.33, 1000.0), (700.0, 400.0)):
            flux, resistance, drop = problems.lateral_mean(z, w0)
            # Both are closed forms; a few roundings of a rise near 1 K.
            np.testing.assert_allclose(flux(h) * (1 / h[1] + resistance) - drop, problems.w0_exact(z, h, w0), atol=1e-13)

    def test_equals_the_mean_of_a_3d_solution_in_layers_with_partial_sources(self):
        problem = problems.load_problem(W1_CFG)
        table = {"start": "mean", "amg_kind": "smoothed_aggregation", "amg_cycle": "V", "amg_reuse": "fixed"}
        gaps = []
        for n in ([8, 8, 22], [8, 8, 44]):
            grid = classical.make_grid(problem, n)
            parts = classical.assemble_parts(problem, grid)
            h = np.array([350.0, 900.0])
            start = classical.start(problem, grid, table)(h)
            x, _ = classical.solve(classical.system(parts, h), parts["b"], "cg_amg",
                                   classical.prepare(parts, "cg_amg", table), 1e-12, 1000, start)
            mean = x.reshape(n).mean(axis=(0, 1))
            gaps.append(np.max(np.abs(mean / start[: n[2]] - 1)))
        # The 3D mean carries the z error of the scheme, so it closes in on the closed form at second order.
        self.assertLess(gaps[1], 1e-3)
        self.assertGreater(gaps[0] / gaps[1], 3.5)


if __name__ == "__main__":
    unittest.main()
