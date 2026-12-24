"""Tests for classical.py on the W0 config and the three-layer W1-like fixture."""

import itertools
import tomllib
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.sparse.linalg import cg, spilu

from pinn_energy_break_even import classical, evaluate, problems

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


W0_CFG = read(ROOT / "configs" / "w0-problem.toml")
W1_CFG = read(ROOT / "tests" / "fixtures" / "w1-like.toml")
W0 = problems.load_problem(W0_CFG)
W1 = problems.load_problem(W1_CFG)
# Test settings for the CG methods; the sweep (#32) chooses the real ones.
CLASSICAL = {"amg_kind": "smoothed_aggregation", "amg_cycle": "V", "ilu_drop_tol": 1e-4, "ilu_fill_factor": 10}
RTOL, MAXITER = 1e-8, 500
H = (333.33, 1000.0)


def total_power_w(problem):
    s = problem["sources"]
    return float(np.sum(s[:, 6] * np.prod(s[:, 1:6:2] - s[:, 0:6:2], axis=1)))


def orders(errors):
    """Observed order between grids refined by 2."""
    errors = np.array(errors)
    return np.log(errors[:-1] / errors[1:]) / np.log(2)


def lu(problem, n, h):
    grid = classical.make_grid(problem, n)
    parts = classical.assemble_parts(problem, grid)
    return grid, parts, classical.system(parts, h)


def direct_matrix(problem, grid, h):
    """Dense matrix built cell by cell from the flux between neighbours, without assemble_parts."""
    widths = [np.diff(e) for e in grid["edges"]]
    n = [len(w) for w in widths]
    k = problems.conductivity(grid["centres"][2], problem)
    a = np.zeros((np.prod(n), np.prod(n)))
    for i, j, l in itertools.product(*map(range, n)):
        row = (i * n[1] + j) * n[2] + l
        cell = (i, j, l)
        for axis, step in itertools.product(range(3), (-1, 1)):
            other = list(cell)
            other[axis] += step
            area = np.prod([widths[other_axis][cell[other_axis]] for other_axis in range(3) if other_axis != axis])
            if 0 <= other[axis] < n[axis]:
                resistance = sum(widths[axis][c[axis]] / (2 * k[c[2]]) for c in (cell, other))
                a[row, row] += area / resistance
                a[row, (other[0] * n[1] + other[1]) * n[2] + other[2]] -= area / resistance
            elif axis == 2:
                h_face = h[0] if step == 1 else h[1]
                a[row, row] += area / (widths[2][l] / (2 * k[l]) + 1 / h_face)
    return a


class GridTest(unittest.TestCase):
    def test_interfaces_on_faces_and_off_faces(self):
        grid = classical.make_grid(W1, (2, 3, 22))
        for z in W1["layer_z_m"]:
            self.assertIn(z, grid["edges"][2])
        self.assertEqual([len(c) for c in grid["centres"]], [2, 3, 22])
        with self.assertRaisesRegex(ValueError, "inside a cell"):
            classical.make_grid(W1, (2, 2, 10))


class ManufacturedTest(unittest.TestCase):
    def errors(self, problem, sequence):
        found = []
        for n in sequence:
            grid, parts, a = lu(problem, n, H)
            b, theta = classical.manufactured(problem, grid, H)
            x, _ = classical.solve(a, b, "lu", None, RTOL, MAXITER)
            found.append(evaluate.rel_l2(x, theta))
        return found

    def test_one_layer_is_second_order(self):
        found = orders(self.errors(W0, [(4, 4, 4), (8, 8, 8), (16, 16, 16)]))
        self.assertTrue(np.all(found >= 1.9), found)

    def test_layer_jump_and_robin_faces_are_second_order(self):
        found = orders(self.errors(W1, [(2, 2, 11), (4, 4, 22), (8, 8, 44)]))
        self.assertTrue(np.all(found >= 1.9), found)


class W0Test(unittest.TestCase):
    def test_heat_layer_edges_on_faces_is_second_order(self):
        G = problems.output_grid(W0_CFG, W0)
        found = []
        for n_z in (11, 22, 44):
            grid, parts, a = lu(W0, (1, 1, n_z), H)
            x, _ = classical.solve(a, parts["b"], "lu", None, RTOL, MAXITER)
            found.append(evaluate.rel_l2(classical.interpolation(grid, G)(x), problems.w0_exact(G[:, 2], H, W0)))
        self.assertTrue(np.all(orders(found) >= 1.9), orders(found))

    def test_heat_layer_edges_inside_cells_keep_total_power(self):
        for n_z in (8, 16, 32):
            grid = classical.make_grid(W0, (1, 1, n_z))
            edges_z = grid["edges"][2]
            self.assertFalse(np.any(np.isin(W0["sources"][0, 4:6], edges_z)))
            b = classical.assemble_parts(W0, grid)["b"]
            # A sum of n_z products: a few rounding steps per term.
            self.assertAlmostEqual(b.sum() / total_power_w(W0), 1.0, delta=1e-13)


class MatrixTest(unittest.TestCase):
    def test_system_equals_direct_assembly_for_five_random_h(self):
        grid = classical.make_grid(W1, (3, 2, 11))
        parts = classical.assemble_parts(W1, grid)
        rng = np.random.default_rng(18)
        for h in rng.uniform(*W1["h_box"][0], size=(5, 2)):
            a = classical.system(parts, h).toarray()
            # Both sum the same few terms per entry in a different order: a few rounding steps.
            self.assertLessEqual(np.abs(a - direct_matrix(W1, grid, h)).max(), 1e-12 * np.linalg.norm(a))

    def test_matrix_is_symmetric_positive_definite(self):
        a = lu(W1, (3, 3, 11), H)[2].toarray()
        # Each entry and its transpose come from the same conductance, so they agree to rounding.
        self.assertLessEqual(np.linalg.norm(a - a.T), 1e-14 * np.linalg.norm(a))
        np.linalg.cholesky(a)

    def test_bad_h_raises(self):
        parts = classical.assemble_parts(W1, classical.make_grid(W1, (2, 2, 11)))
        for h in ((np.nan, 500.0), (500.0, np.inf), (0.0, 500.0)):
            with self.assertRaises(ValueError):
                classical.system(parts, h)


class SolverTest(unittest.TestCase):
    def setUp(self):
        self.grid, self.parts, self.a = lu(W1, (4, 4, 11), H)
        self.b = self.parts["b"]

    def run_method(self, method, reuse="fixed", **kwargs):
        setup = classical.prepare(self.parts, method, {**CLASSICAL, "amg_reuse": reuse})
        return classical.solve(self.a, self.b, method, setup, RTOL, kwargs.pop("maxiter", MAXITER), **kwargs)

    def test_methods_agree(self):
        x_lu, iters = self.run_method("lu")
        self.assertEqual(iters, 0)
        # Relative error <= condition number times relative residual, and CG stops at residual rtol |b|.
        tolerance = np.linalg.cond(self.a.toarray()) * RTOL
        for method, reuse in (("cg_amg", "fixed"), ("cg_amg", "per_query"), ("cg_ilu", None), ("cg_lu", None)):
            x, iters = self.run_method(method, reuse)
            self.assertGreater(iters, 0)
            self.assertLessEqual(evaluate.rel_l2(x, x_lu), tolerance, (method, reuse))

    def test_spilu_preconditioner_is_not_symmetric(self):
        ilu = spilu(self.a.tocsc(), drop_tol=CLASSICAL["ilu_drop_tol"], fill_factor=CLASSICAL["ilu_fill_factor"])
        p = ilu.solve(np.eye(self.a.shape[0]))
        # Measured, not required: the asymmetry is far above rounding, so CG theory does not cover cg_ilu.
        self.assertGreater(np.linalg.norm(p - p.T) / np.linalg.norm(p), 1e-6)

    def test_cg_raises_at_its_iteration_cap(self):
        for method in ("cg_amg", "cg_ilu", "cg_lu"):
            with self.assertRaisesRegex(RuntimeError, r"cap of 1 iterations with residual \d"):
                self.run_method(method, maxiter=1)

    def test_iteration_count_is_the_callback_count(self):
        calls = []

        def spy(*args, callback, **kwargs):
            return cg(*args, callback=lambda xk: (calls.append(1), callback(xk)), **kwargs)

        with mock.patch.object(classical, "cg", spy):
            _, iters = self.run_method("cg_amg")
        self.assertEqual(iters, len(calls))
        self.assertGreater(iters, 0)
        x_lu, _ = self.run_method("lu")
        self.assertEqual(self.run_method("cg_amg", x0=x_lu)[1], 0)

    def test_a_stored_solution_answers_its_own_h_without_an_iteration_and_shortens_others(self):
        setup = classical.prepare(self.parts, "cg_lu", CLASSICAL)
        table = {"start": "stored"}
        stored = classical.start(W1, self.grid, table, self.parts)
        mean = classical.start(W1, self.grid, {"start": "mean"})
        centre = W1["h_box"].mean(axis=1)
        for h, most in ((centre, 0), (np.array(H), None)):
            a = classical.system(self.parts, h)
            x, iters = classical.solve(a, self.b, "cg_lu", setup, 1e-9, MAXITER, stored(h))
            plain, from_mean = classical.solve(a, self.b, "cg_lu", setup, 1e-9, MAXITER, mean(h))
            self.assertLessEqual(iters, from_mean if most is None else most)
            # Whatever the start, the residual of this h's own system meets rtol.
            self.assertLessEqual(np.linalg.norm(self.b - a @ x), 1e-9 * np.linalg.norm(self.b) * (1 + 1e-6))
            self.assertLess(evaluate.rel_l2(x, plain), 1e-6)
        with self.assertRaisesRegex(ValueError, "expected 'mean', 'stored'"):
            classical.start(W1, self.grid, {"start": "other"}, self.parts)

    def test_rebuild_gives_the_same_answer_and_builds_everything_in_the_query(self):
        for method, reuse in (("cg_amg", "per_query"), ("lu", None)):
            table = {**CLASSICAL, "method": method, "amg_reuse": reuse, "rtol": RTOL, "maxiter": MAXITER, "start": "mean"}
            kept = classical.solver(W1, self.grid, table)
            with mock.patch.object(classical, "assemble_parts", wraps=classical.assemble_parts) as assemble:
                afresh = classical.solver(W1, self.grid, {**table, "rebuild": True})
                self.assertEqual(assemble.call_count, 0)
                answers = [afresh(h) for h in (H, H)]
                self.assertEqual(assemble.call_count, 2)
            # PyAMG starts its spectral radius estimate from a random vector, so two builds agree only to rounding.
            for x, _ in answers:
                np.testing.assert_allclose(x, kept(H)[0], rtol=1e-9)

    def test_energy_balance(self):
        x, _ = self.run_method("cg_amg")
        h = np.array(H)
        out_w = sum(
            np.sum(area / (r_half + 1 / h_face) * x[cells])
            for (cells, area, r_half), h_face in zip(self.parts["robin"], h)
        )
        # Rows of A0 sum to zero, so outflow minus power is the sum of residuals, at most sqrt(N) rtol |b|.
        bound = np.sqrt(len(x)) * RTOL * np.linalg.norm(self.b)
        self.assertLessEqual(abs(out_w - self.b.sum()), bound)
        # A sum of cell powers: a few rounding steps per term.
        self.assertAlmostEqual(self.b.sum() / total_power_w(W1), 1.0, delta=1e-13)

    def test_unknown_method_raises(self):
        with self.assertRaises(ValueError):
            classical.prepare(self.parts, "gmres", CLASSICAL)
        with self.assertRaises(ValueError):
            classical.solve(self.a, self.b, "gmres", None, RTOL, MAXITER)


def layered_field(problem, points, slope_xy, flux):
    """2 + slope_xy . (x, y) + f(z) at points (M, 3) in m, with f linear in each layer and k f' = flux in every layer.

    Such a rise carries the same flux through every interface, as a solution does, so it has a kink wherever k jumps.
    """
    z_layers, k = problem["layer_z_m"], problem["k_w_per_mk"]
    base = np.concatenate([[0.0], np.cumsum(flux / k * np.diff(z_layers))])
    layer = np.clip(np.searchsorted(z_layers, points[:, 2], side="right") - 1, 0, len(k) - 1)
    return 2.0 + points[:, :2] @ slope_xy + base[layer] + flux / k[layer] * (points[:, 2] - z_layers[layer])


class TransformTest(unittest.TestCase):
    def test_it_solves_the_same_system_as_lu_for_any_h(self):
        rng = np.random.default_rng(3)
        for problem, n in ((W1, (4, 5, 11)), (W1, (6, 3, 22)), (W0, (1, 1, 22))):
            grid = classical.make_grid(problem, n)
            parts, direct = classical.assemble_parts(problem, grid), classical.transform(problem, grid)
            for h in (H, *rng.uniform(*problem["h_box"][0], size=(3, 2))):
                x_lu, _ = classical.solve(classical.system(parts, h), parts["b"], "lu", None, None, None)
                # Two direct solves of one well-conditioned system: rounding only.
                self.assertLess(evaluate.rel_l2(direct(h), x_lu), 1e-11)

    def test_solver_gives_every_method_through_one_call(self):
        grid = classical.make_grid(W1, (4, 4, 11))
        expected = classical.transform(W1, grid)(H)
        for method in ("transform", "lu", "cg_amg", "cg_ilu", "cg_lu"):
            names = []

            def timed(name, f, *args):
                names.append(name)
                return f(*args)

            query = classical.solver(W1, grid, {**CLASSICAL, "method": method, "amg_reuse": "fixed", "start": "mean",
                                                "rtol": RTOL, "maxiter": MAXITER}, timed)
            x, iters = query(H)
            self.assertLess(evaluate.rel_l2(x, expected), 1e-6, method)
            self.assertEqual(iters == 0, method in ("transform", "lu"))
            self.assertEqual("assembly" in names, method != "transform")
        # A start that already solves the system leaves CG nothing to do.
        self.assertEqual(query(H, expected)[1], 0)


class InterpolationTest(unittest.TestCase):
    def check_layered(self, problem, n, n_xyz, slope_xy, flux=2000.0):
        grid = classical.make_grid(problem, n)
        G = problems.output_grid({"grid_out": {"n_xyz": n_xyz}}, problem)
        centres = np.stack(np.meshgrid(*grid["centres"], indexing="ij"), axis=-1).reshape(-1, 3)
        field = layered_field(problem, centres, slope_xy, flux)
        # Exact up to rounding: linear between nodes, and the face value of the half cells in series is the exact
        # value on each interface.
        np.testing.assert_allclose(classical.interpolation(grid, G)(field), layered_field(problem, G, slope_xy, flux),
                                   rtol=1e-12)
        return grid, G, field

    def test_layered_field_is_exact_on_all_points_faces_and_interfaces(self):
        # Interfaces at 4 and 6 of 22 z cells, and G with points on both (every 0.05 mm in z).
        grid, G, field = self.check_layered(W1, (3, 4, 22), [5, 6, 12], np.array([300.0, -700.0]))
        np.testing.assert_array_equal(grid["interfaces"], [4, 6])
        np.testing.assert_array_equal(grid["k_z"], np.repeat(W1["k_w_per_mk"], [4, 2, 16]))
        # The case needs the interface nodes: linear interpolation between the cell centres alone misses the kink.
        centres_only = RegularGridInterpolator(grid["centres"], field.reshape(3, 4, 22), bounds_error=False,
                                               fill_value=None)(G)
        self.assertGreater(np.max(np.abs(centres_only - layered_field(W1, G, np.array([300.0, -700.0]), 2000.0))), 1e-3)

    def test_axis_with_one_cell_is_constant(self):
        self.check_layered(W1, (1, 4, 11), [3, 5, 7], np.array([0.0, -700.0]))
        self.check_layered(W0, (1, 1, 11), W0_CFG["grid_out"]["n_xyz"], np.array([0.0, 0.0]))

    def test_one_layer_has_no_interface_nodes(self):
        # W0 has one layer, so this is the plain linear interpolation from the cell centres, as before #22.
        grid = classical.make_grid(W0, (1, 1, 44))
        self.assertEqual(len(grid["interfaces"]), 0)
        G = problems.output_grid(W0_CFG, W0)
        x = np.sin(np.linspace(0.0, 3.0, 44))
        plain = RegularGridInterpolator([grid["centres"][2]], x, bounds_error=False, fill_value=None)(G[:, 2:])
        # The same two products and one sum per point, in another order.
        np.testing.assert_allclose(classical.interpolation(grid, G)(x), plain, rtol=1e-14)

    def test_smooth_fill_puts_the_closed_form_mean_on_every_height(self):
        G = problems.output_grid({"grid_out": {"n_xyz": [5, 6, 12]}}, W1)
        flux, resistance, drop = problems.lateral_mean(G[:, 2], W1)
        mean = flux(H) * (1 / H[1] + resistance) - drop
        for n in ((3, 4, 11), (1, 1, 22)):
            grid = classical.make_grid(W1, n)
            for fill in ("smooth", "smooth_z"):
                # Any field without variation in x and y becomes the closed form, whatever its own values are.
                x = np.tile(np.random.default_rng(1).uniform(1.0, 2.0, n[2]), n[0] * n[1])
                filled = classical.interpolation(grid, G, fill=fill, problem=W1)(x, H)
                np.testing.assert_allclose(filled, mean, rtol=1e-12)

    def test_smooth_fill_is_more_accurate_than_the_linear_one_on_a_solution_shape(self):
        # A field with no slope at the sides and no mean over x and y, on top of the closed-form mean.
        G = problems.output_grid({"grid_out": {"n_xyz": [21, 21, 12]}}, W1)

        def rise(points):
            flux, resistance, drop = problems.lateral_mean(points[:, 2], W1)
            wave = np.cos(np.pi * points[:, 0] / W1["size_m"][0]) * np.cos(2 * np.pi * points[:, 1] / W1["size_m"][1])
            return flux(H) * (1 / H[1] + resistance) - drop + wave

        errors = {}
        for n in ((5, 5, 22), (10, 10, 22)):
            grid = classical.make_grid(W1, n)
            for fill in classical.FILLS:
                filled = classical.interpolation(grid, G, fill=fill, problem=W1)(rise(classical.cell_points(grid)), H)
                errors[n, fill] = evaluate.rel_l2(filled, rise(G))
        for fill in ("smooth", "smooth_z"):
            self.assertLess(errors[(5, 5, 22), fill], errors[(5, 5, 22), "linear"] / 3)
            # A cubic spline has order 4, so half the spacing gives far less than a quarter of the error.
            self.assertLess(errors[(10, 10, 22), fill], errors[(5, 5, 22), fill] / 8)

    def test_unknown_fill_raises(self):
        with self.assertRaisesRegex(ValueError, "unknown fill"):
            classical.interpolation(classical.make_grid(W0, (1, 1, 11)), problems.output_grid(W0_CFG, W0), fill="cubic")

    def test_point_outside_the_chip_raises(self):
        grid = classical.make_grid(W0, (1, 1, 11))
        with self.assertRaises(ValueError):
            classical.interpolation(grid, np.array([[0.0, 0.0, -1e-6]]))
        with self.assertRaisesRegex(ValueError, "not a tensor grid"):
            classical.interpolation(grid, np.array([[0.0, 0.0, 1e-4], [1e-4, 1e-4, 2e-4]]))

    def test_float32_output_agrees_with_float64(self):
        grid = classical.make_grid(W1, (3, 4, 22))
        G = problems.output_grid({"grid_out": {"n_xyz": [5, 6, 12]}}, W1)
        x = np.random.default_rng(0).uniform(1.0, 2.0, 3 * 4 * 22)
        single = classical.interpolation(grid, G, np.float32)(x)
        self.assertEqual(single.dtype, np.float32)
        # A few float32 roundings (6e-8 each) in three products.
        np.testing.assert_allclose(single, classical.interpolation(grid, G)(x), rtol=2e-6)


if __name__ == "__main__":
    unittest.main()
