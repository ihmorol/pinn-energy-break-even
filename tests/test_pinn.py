"""Tests for pinn.py on the W0 config and the W1-like fixture, in float64 on CPU."""

import copy
import inspect
import tomllib
import unittest
from pathlib import Path

import numpy as np
import torch

from pinn_energy_break_even import classical, evaluate, pinn, problems

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


W0 = read(ROOT / "configs" / "w0-problem.toml") | read(ROOT / "tests" / "fixtures" / "w0-pinn.toml")
W1 = read(ROOT / "tests" / "fixtures" / "w1-like.toml") | read(ROOT / "tests" / "fixtures" / "w1-like-pinn.toml")
STOP_REASONS = {"target_met", "budget_done", "lbfgs_converged", "optimizer_stalled", "diverged", "stopped"}


def setup(cfg, **pinn_changes):
    """Problem, scaled problem and [pinn] table, with some [pinn] values changed."""
    cfg_pinn = cfg["pinn"] | pinn_changes
    problem = problems.load_problem(cfg)
    return problem, pinn.scaled(problem, cfg_pinn), cfg_pinn


def uniform(sp, seed):
    """Seeded draw(n) for pinn.sample."""
    gen = torch.Generator().manual_seed(seed)
    return lambda n: torch.rand(n, len(sp["bounds"]), generator=gen, dtype=sp["bounds"].dtype)


def validation(cfg, problem, refs=None):
    """Validation data for train: h rows, reference rises on G (W0 exact unless given), and G."""
    G = problems.output_grid(cfg, problem)
    h = problems.parameter_sets(cfg)["val"]
    if refs is None:
        refs = np.array([problems.w0_exact(G[:, 2], row, problem) for row in h])
    return {"h": h, "rise_k": refs, "coords_m": G}


def relative(a, b):
    return (torch.linalg.norm(a - b) / torch.linalg.norm(b)).item()


def layered_1d(sp, p):
    """Exact θ in z for one p = (p_top, p_bot) in mm, as u(X, layer); every source must cover the whole x-y area.

    Each region between layer interfaces and source faces holds θ = a + b z - c z² with c = s / (2 κ). The
    Robin faces, and continuity of θ and κ ∂θ/∂z between regions, give one linear system for every a and b.
    """
    zc, z_layers, kappa_layers = sp["zc"], sp["layer_z_mm"].numpy(), sp["kappa"].numpy()
    lo, hi, s = sp["src_lo"].numpy()[:, zc], sp["src_hi"].numpy()[:, zc], sp["s"].numpy()
    edges = np.unique(np.concatenate([z_layers, lo, hi]))
    mid = (edges[:-1] + edges[1:]) / 2
    layer = np.searchsorted(z_layers[1:-1], mid, side="right")
    kappa = kappa_layers[layer]
    c = ((lo <= mid[:, None]) & (mid[:, None] <= hi)) @ s / (2 * kappa)
    n, (p_top, p_bot), top = len(mid), p, edges[-1]
    A, rhs = np.zeros((2 * n, 2 * n)), np.zeros(2 * n)
    A[0, :2] = 1, -p_bot
    A[1, -2:] = 1, top + p_top
    rhs[1] = c[-1] * top**2 + 2 * c[-1] * top * p_top
    for i, e in enumerate(edges[1:-1]):
        A[2 + 2 * i, 2 * i : 2 * i + 4] = 1, e, -1, -e
        rhs[2 + 2 * i] = (c[i] - c[i + 1]) * e**2
        A[3 + 2 * i, [2 * i + 1, 2 * i + 3]] = kappa[i], -kappa[i + 1]
        rhs[3 + 2 * i] = 2 * e * (kappa[i] * c[i] - kappa[i + 1] * c[i + 1])
    a, b = np.linalg.solve(A, rhs).reshape(n, 2).T
    layers = np.arange(len(kappa_layers))
    first, last = np.searchsorted(layer, layers), np.searchsorted(layer, layers, side="right") - 1
    a, b, c, first, last, inner = map(torch.as_tensor, (a, b, c, first, last, edges[1:-1]))

    def u(X, layer_rows=None):
        z = X[:, zc]
        region = torch.searchsorted(inner, z.detach().contiguous(), right=True)
        if layer_rows is not None:
            region = torch.minimum(torch.maximum(region, first[layer_rows]), last[layer_rows])
        return (a[region] + b[region] * z - c[region] * z**2)[:, None]

    return u


def autograd_jet(u):
    """The same outputs as Model.jet for any θ = u(X, layer) (B, 1), by nested autograd: slow, but independent of it."""
    def jet(X, layer, laplacian):
        X = X.detach().requires_grad_(True)
        theta = u(X, layer)
        (g,) = torch.autograd.grad(theta.sum(), X, create_graph=True)
        c = X.shape[1] - 2
        lap = sum(torch.autograd.grad(g[:, i].sum(), X, create_graph=True)[0][:, i] for i in range(c)) if laplacian else None
        return theta[:, 0], g[:, :c], lap

    return jet


class ResidualTest(unittest.TestCase):
    def test_jet_and_its_loss_gradient_equal_nested_autograd(self):
        cases = [(W0, {}), (W0, {"interface": "per_layer", "split_z_m": [0.25e-3, 0.30e-3]})] + [
            (W1, {"interface": i, "sides": s}) for i in ("single", "per_layer") for s in ("loss", "transform")] + [
            (W1, {"interface": "per_layer", "sides": "transform", "cosines": 3})]
        for device in ["cpu"] + ["cuda"] * torch.cuda.is_available():
            for cfg, changes in cases:
                _, sp, cfg_pinn = setup(cfg, device=device, **changes)
                model = pinn.Model(cfg_pinn, sp, seed=0)
                gen = torch.Generator(device).manual_seed(6)
                d = len(sp["bounds"])
                pts = pinn.sample(sp, cfg["train"]["points"] | {"interface": 8},
                                  lambda n: torch.rand(n, d, generator=gen, dtype=torch.float64, device=device))
                found = []
                for jet in (model.jet, autograd_jet(model)):
                    r = pinn.residuals(jet, pts, sp)
                    model.zero_grad()
                    sum(torch.mean(v**2) for v in r.values()).backward()
                    found.append((r, [q.grad.clone() for q in model.parameters()]))
                (fast, fast_grad), (slow, slow_grad) = found
                self.assertEqual(set(fast), set(slow))
                with self.subTest(device=device, workload=cfg["problem"]["workload"], **changes):
                    # float64 rounding in a few hundred operations, relative to the size of each quantity.
                    for key in fast:
                        self.assertLess(relative(fast[key], slow[key]), 1e-11, key)
                    for a, b in zip(fast_grad, slow_grad, strict=True):
                        self.assertLess(relative(a, b), 1e-10)

    def test_manufactured_theta_has_zero_residuals_for_both_interface_candidates(self):
        split = {"interface": "per_layer", "split_z_m": [0.25e-3, 0.30e-3]}
        cases = [("W0", W0, {"interface": "single"}, {"pde", "top", "bottom"})] + [
            ("W0", W0, split, {"pde", "top", "bottom", "interface"}),
            ("W1-like", W1, {"interface": "single"}, {"pde", "top", "bottom", "side"}),
            ("W1-like", W1, {"interface": "per_layer"}, {"pde", "top", "bottom", "side", "interface"}),
        ]
        for name, cfg, changes, keys in cases:
            interface = changes["interface"]
            _, sp, _ = setup(cfg, **changes)
            if name == "W1-like":
                # Spread both sources over the whole x-y area, so θ has a closed form; the input stays 5D.
                sp["src_lo"][:, :2], sp["src_hi"][:, :2] = sp["bounds"][:2, 0], sp["bounds"][:2, 1]
            pts = pinn.sample(sp, cfg["train"]["points"] | {"interface": 8}, uniform(sp, 0))
            for p in sp["bounds"][-2:].T:
                for X in pts.values():
                    X[:, -2:] = p
                r = pinn.residuals(autograd_jet(layered_1d(sp, p.numpy())), pts, sp)
                self.assertEqual(set(r), keys)
                for key, value in r.items():
                    with self.subTest(workload=name, interface=interface, p=p.tolist(), residual=key):
                        # θ is at most a few hundred, so float64 rounding leaves residuals near 1e-13.
                        self.assertLess(value.abs().max().item(), 1e-10)


    def test_split_z_adds_layers_with_the_conductivity_of_the_layer_around_them(self):
        _, sp, cfg_pinn = setup(W1, split_z_m=[0.05e-3, 0.3e-3])
        self.assertEqual(sp["layer_z_mm"].tolist(), [0.0, 0.05, 0.1, 0.15, 0.3, 0.55])
        self.assertEqual(sp["kappa"].tolist(), [20.0, 20.0, 1.0, 3.0, 3.0])
        self.assertEqual(len(pinn.Model(cfg_pinn, sp, seed=0).nets), 5)
        for changes in ({"split_z_m": [0.0]}, {"split_z_m": [0.55e-3]}, {"interface": "single", "split_z_m": [0.3e-3]}):
            with self.subTest(**changes), self.assertRaisesRegex(ValueError, "split_z_m"):
                setup(W1, **changes)


class EnergyTest(unittest.TestCase):
    """The energy loss: at the exact solution its first variation vanishes, and its slopes are those of the network."""

    def variation(self, sp, p, change=1.0):
        """dE/dε and d²E/dε² of θ + ε φ at ε = 0, for the exact θ of p and a smooth φ, over a large Sobol sample."""
        exact = layered_1d(sp, p.numpy())
        size, z_top = sp["bounds"][:2, 1], sp["layer_z_mm"][-1]

        def phi(X):
            x, y, z = X[:, 0] / size[0], X[:, 1] / size[1], X[:, 2] / z_top
            return ((1 + torch.cos(torch.pi * x) * torch.cos(2 * torch.pi * y)) * (0.4 + z**2 - 0.7 * z))[:, None]

        counts = {"interior": 2**13, "source": 2**13, "top": 2**12, "bottom": 2**12}
        sobol = torch.quasirandom.SobolEngine(5, scramble=True, seed=0)
        pts = pinn.sample(sp, counts, lambda n: sobol.draw(n, dtype=torch.float64))
        for X in pts.values():
            X[:, -2:] = p * change
        found = []
        for eps in (-1e-2, 0.0, 1e-2):
            u = lambda X, layer=None, e=eps: exact(X, layer) + e * phi(X)  # noqa: E731
            field = type("Field", (), {"jet": staticmethod(autograd_jet(u)), "__call__": lambda self, X, u=u: u(X)})()
            found.append(sum(pinn.energy(field, pts, sp).values()).item())
        return (found[2] - found[0]) / 2e-2, (found[2] - 2 * found[1] + found[0]) / 1e-4

    def test_the_exact_solution_is_the_minimum(self):
        _, sp, _ = setup(W1, interface="single", sides="transform")
        # Both sources over the whole x-y area, so θ has a closed form with layers, Robin faces and flux continuity.
        sp["src_lo"][:, :2], sp["src_hi"][:, :2] = sp["bounds"][:2, 0], sp["bounds"][:2, 1]
        for p in sp["bounds"][-2:].T:
            slope, bend = self.variation(sp, p)
            self.assertGreater(bend, 0)
            # The slope in units of the curvature is how far the minimum is from θ along φ. θ is of order 10 here, and
            # the sample integrates to about 1e-3; a 10% error in p moves the minimum far more.
            self.assertLess(abs(slope / bend), 0.02)
            self.assertGreater(abs(self.variation(sp, p, 1.1)[0] / bend), 0.1)

    def test_slopes_with_cosine_and_layer_inputs_equal_autograd(self):
        for dtype, tolerance in (("float64", 1e-12), ("float32", 1e-5)):
            problem, sp, cfg_pinn = setup(W1, interface="single", sides="transform", cosines=4, layer_inputs=True,
                                          output_scale=0.1, dtype=dtype)
            model = pinn.Model(cfg_pinn, sp, seed=0)
            draw = uniform(sp, 1)
            X = pinn.sample(sp, W1["train"]["points"], draw)["interior"]
            layer = pinn._layer(X[:, 2], sp["layer_z_mm"])
            theta, slopes, _ = model.jet(X, layer, False)
            Xg = X.clone().requires_grad_(True)
            plain = model(Xg)[:, 0]
            (g,) = torch.autograd.grad(plain.sum(), Xg)
            self.assertLess(relative(theta, plain), tolerance)
            self.assertLess(relative(slopes, g[:, :3]), tolerance)
            coords_m, p = problems.output_grid(W1, problem), sp["bounds"][-2:].mean(dim=1)
            with torch.no_grad():
                plain = model(torch.cat([torch.as_tensor(coords_m * 1e3, dtype=X.dtype), p.expand(len(coords_m), 2)], 1))
            self.assertLess(relative(pinn.deploy(model, pinn.query_input(coords_m, sp))(p), plain[:, 0]), tolerance)
            # Continuous across an interface, although the slope in z jumps there.
            at = torch.tensor([[0.3, 0.4, 0.1, 2.0, 30.0]], dtype=X.dtype)
            self.assertLess(abs(model(at + 1e-6) - model(at - 1e-6)).item(), 1e-3)

    def test_training_by_energy_lowers_it_and_layer_inputs_need_it(self):
        changes = {"interface": "single", "sides": "transform", "cosines": 2, "layer_inputs": True, "mean_part": True,
                   "dtype": "float32"}
        problem, sp, cfg_pinn = setup(W1, **changes)
        val = validation(W1, problem, refs=np.ones((W1["params"]["n_val"], len(problems.output_grid(W1, problem)))))
        points = {"interior": 64, "source": 32, "top": 32, "bottom": 32}
        cfg = W1["train"] | {"loss": "energy", "points": points, "lbfgs_points": points, "adam_steps": 150, "lr": 1e-2,
                             "lbfgs_max_iter": 0, "val_every": 50}
        history = pinn.train(pinn.Model(cfg_pinn, sp, 0), sp, cfg, 0, val)["history"]
        self.assertEqual(set(history[0]["terms"]), {"conduction", "source", "cooling"})
        self.assertLess(np.mean([e["loss"] for e in history[-30:]]), 0)
        with self.assertRaisesRegex(ValueError, "layer_inputs"):
            pinn.train(pinn.Model(cfg_pinn, sp, 0), sp, cfg | {"loss": "residual"}, 0, val)


class DerivativeTest(unittest.TestCase):
    def test_autograd_through_the_input_map_matches_central_differences(self):
        for sides in ("loss", "transform"):
            with self.subTest(sides=sides):
                _, sp, cfg_pinn = setup(W1, sides=sides)
                model = pinn.Model(cfg_pinn, sp, seed=0)
                pts = pinn.sample(sp, W1["train"]["points"], uniform(sp, 1))
                X = pts["interior"]
                eye = torch.eye(X.shape[1], dtype=X.dtype)
                Xg = X.clone().requires_grad_(True)
                (g,) = torch.autograd.grad(model(Xg).sum(), Xg)
                step = 1e-5
                with torch.no_grad():
                    fd = torch.stack([(model(X + step * e) - model(X - step * e))[:, 0] for e in eye], 1) / (2 * step)
                # A 1e-5 mm step: truncation near 1e-10 and rounding near 1e-11, relative to the slopes.
                self.assertLess(relative(g, fd), 1e-6)

                # The PDE residual in the top layer, which has no source and one κ, against a 3-point Laplacian.
                r = pinn.residuals(model.jet, pts, sp)["pde"].detach()
                top = X[:, sp["zc"]] > sp["layer_z_mm"][-2]
                step = 1e-4
                with torch.no_grad():
                    Xt = X[top]
                    lap = sum((model(Xt + step * e) - 2 * model(Xt) + model(Xt - step * e))[:, 0] for e in eye[:3])
                # A 1e-4 mm step: truncation near 1e-8 and rounding near 1e-8, relative to the curvature.
                self.assertLess(relative(r[top], sp["kappa"][-1] * lap / step**2), 1e-6)


class ModelTest(unittest.TestCase):
    def test_per_layer_sends_each_row_to_the_network_of_its_layer(self):
        _, sp, cfg_pinn = setup(W1)
        self.assertEqual(cfg_pinn["interface"], "per_layer")
        model = pinn.Model(cfg_pinn, sp, seed=0)
        z = sp["layer_z_mm"]
        X = pinn.sample(sp, W1["train"]["points"], uniform(sp, 2))["interior"][:5]
        X[:, 2] = torch.stack([(z[0] + z[1]) / 2, (z[1] + z[2]) / 2, (z[2] + z[3]) / 2, z[1], z[2]])
        # The last two rows sit exactly on an interface and take the layer above, as problems.conductivity does.
        expected = torch.tensor([0, 1, 2, 1, 2])
        with torch.no_grad():
            theta = model(X)
            self.assertTrue(torch.equal(theta, model(X, expected)))
            for other in range(3):
                rows = expected != other
                self.assertTrue(torch.all(theta[rows] != model(X, torch.full((5,), other))[rows]))

    def test_side_transform_makes_the_normal_derivative_zero_on_the_sides(self):
        _, sp_loss, _ = setup(W1)
        pts = pinn.sample(sp_loss, W1["train"]["points"], uniform(sp_loss, 3))
        for sides in ("transform", "loss"):
            _, sp, cfg_pinn = setup(W1, sides=sides)
            model = pinn.Model(cfg_pinn, sp, seed=4)
            normal = []
            for axis, key in ((0, "side_x"), (1, "side_y")):
                X = pts[key].clone().requires_grad_(True)
                normal.append(torch.autograd.grad(model(X).sum(), X)[0][:, axis])
            largest = torch.cat(normal).abs().max().item()
            with self.subTest(sides=sides):
                if sides == "transform":
                    # sin(π) is 1.2e-16 in float64, so the slope at the far face is near 1e-15, not exactly 0.
                    self.assertLessEqual(largest, 1e-12)
                else:
                    # Without the transform a random network has a clearly nonzero slope, so the check can fail.
                    self.assertGreater(largest, 1e-6)

    def test_query_input_and_predict_on_g_and_on_any_points(self):
        rng = np.random.default_rng(5)
        for cfg in (W0, W1):
            problem, sp, cfg_pinn = setup(cfg)
            model = pinn.Model(cfg_pinn, sp, seed=0)
            d = len(sp["bounds"])
            for coords_m in (problems.output_grid(cfg, problem), rng.uniform(0, problem["size_m"], (7, 3))):
                with self.subTest(workload=problem["workload"], points=len(coords_m)):
                    p = sp["bounds"][-2:].mean(dim=1)
                    X = torch.cat([torch.as_tensor(coords_m[:, 5 - d :] * 1e3), p.expand(len(coords_m), 2)], dim=1)
                    with torch.no_grad():
                        plain = model(X)[:, 0].numpy()
                    # Double: a few roundings from another batch split. Single: about 6e-8 per operation.
                    for dtype, chunk, atol in (("float64", None, 1e-13), ("float64", 3, 1e-13), ("float32", 5, 2e-6)):
                        fast = pinn.scaled(problem, {**cfg_pinn, "query_dtype": dtype, "query_chunk": chunk})
                        theta = pinn.deploy(model, pinn.query_input(coords_m, fast))(p)
                        self.assertEqual((theta.shape, theta.dtype), ((len(coords_m),), getattr(torch, dtype)))
                        self.assertTrue(theta.is_inference())
                        np.testing.assert_allclose(theta.numpy(), plain, rtol=0, atol=atol)

    def test_answer_on_a_coarse_grid_is_the_network_at_the_cells_and_the_shared_fill(self):
        G = problems.output_grid(W1, problems.load_problem(W1))
        h = np.array([400.0, 900.0])
        changes = [{"interface": "single"}, {"interface": "per_layer"}, {"interface": "single", "mean_part": True}]
        # On a PC with a GPU the same checks also cover the query path of the W1 rerun.
        if torch.cuda.is_available():
            changes += [{**change, "device": "cuda"} for change in changes]
        for change in changes:
            problem, sp, cfg_pinn = setup(W1, **change)
            model = pinn.Model(cfg_pinn, sp, seed=0)
            p = problems.p_from_h(h, problem) * pinn.MM_PER_M
            whole = pinn.rise_k(pinn.deploy(model, pinn.query_input(G, sp))(p), problem).cpu().numpy()
            np.testing.assert_array_equal(pinn.answer(model, sp, G, cfg_pinn)(h), whole)
            cells = [2, 3, 11]
            grid = classical.make_grid(problem, cells)
            points = classical.cell_points(grid)
            at_cells = pinn.rise_k(pinn.deploy(model, pinn.query_input(points, sp))(p), problem)
            for fill in ("smooth", "smooth_z"):
                to_G = classical.interpolation(grid, G, np.float32, fill, problem)
                expected = to_G(at_cells.cpu().numpy(), h)
                for where in ("host", "device"):
                    with self.subTest(change=change, fill=fill, where=where):
                        table = {**cfg_pinn, "query_cells": cells, "query_fill": fill, "fill_on": where}
                        got = pinn.answer(model, sp, G, table)(h)
                        self.assertEqual((type(got), got.dtype, got.shape), (np.ndarray, np.float32, (len(G),)))
                        # Float32 products of values near 10 K; the mean cancels in single precision.
                        np.testing.assert_allclose(got, expected, rtol=0, atol=2e-5)
                np.testing.assert_allclose(to_G.on(at_cells.float(), h).cpu().numpy(), expected, rtol=0, atol=2e-5)
        with self.assertRaisesRegex(ValueError, "smooth query_fill"):
            pinn.answer(model, sp, G, {**cfg_pinn, "query_cells": cells, "query_fill": "linear"})

    def test_mean_part_leaves_only_the_deviation_from_the_lateral_mean_to_the_network(self):
        # W0 has no deviation: with a network that is zero, every residual vanishes and the query is the exact solution.
        problem, sp, cfg_pinn = setup(W0, mean_part=True)
        model = pinn.Model(cfg_pinn, sp, seed=0)
        for q in model.parameters():
            torch.nn.init.zeros_(q)
        pts = pinn.sample(sp, W0["train"]["points"], uniform(sp, 0))
        for key, value in pinn.residuals(model.jet, pts, sp).items():
            self.assertLess(value.abs().max().item(), 1e-10, key)
        coords_m, h = problems.output_grid(W0, problem), np.array([400.0, 900.0])
        rise = pinn.rise_k(pinn.deploy(model, pinn.query_input(coords_m, sp))(problems.p_from_h(h, problem) * 1e3), problem)
        np.testing.assert_allclose(rise.numpy(), problems.w0_exact(coords_m[:, 2], h, problem), atol=1e-12)

        # With partial sources: mean plus network, in the PDE residual and in the query.
        problem, plain, cfg_pinn = setup(W1)
        lifted = pinn.scaled(problem, {**cfg_pinn, "mean_part": True})
        model = pinn.Model(cfg_pinn, plain, seed=0)
        pts = pinn.sample(plain, W1["train"]["points"], uniform(plain, 0))
        z = pts["interior"][:, 2]
        src = problem["sources"]
        share = (src[:, 1] - src[:, 0]) * (src[:, 3] - src[:, 2]) / (problem["size_m"][0] * problem["size_m"][1])
        in_z = (z[:, None] >= plain["src_lo"][:, 2]) & (z[:, None] <= plain["src_hi"][:, 2])
        expected = in_z.to(torch.float64) @ (plain["s"] * torch.as_tensor(share))
        a, b = pinn.residuals(model.jet, pts, plain), pinn.residuals(model.jet, pts, lifted)
        np.testing.assert_allclose((a["pde"] - b["pde"]).detach().numpy(), expected.numpy(), atol=1e-9)
        for key in ("top", "bottom", "side", "interface"):
            self.assertTrue(torch.equal(a[key], b[key]))
        coords_m = problems.output_grid(W1, problem)
        flux, resistance, drop = problems.lateral_mean(coords_m[:, 2], problem)
        p = problems.p_from_h(h, problem) * 1e3
        rises = [pinn.rise_k(pinn.deploy(model, pinn.query_input(coords_m, sp))(p), problem).numpy() for sp in (plain, lifted)]
        np.testing.assert_allclose(rises[1] - rises[0], flux(h) * (1 / h[1] + resistance) - drop, atol=1e-10)

    def test_deploy_uses_the_side_transform_of_the_model(self):
        problem, _, cfg_pinn = setup(W1)
        sp = pinn.scaled(problem, {**cfg_pinn, "sides": "transform"})
        model = pinn.Model(cfg_pinn, sp, seed=0)
        coords_m, p = problems.output_grid(W1, problem), sp["bounds"][-2:].mean(dim=1)
        with torch.no_grad():
            plain = model(torch.cat([torch.as_tensor(coords_m * 1e3), p.expand(len(coords_m), 2)], dim=1))[:, 0]
        theta = pinn.deploy(model, pinn.query_input(coords_m, sp))(p)
        np.testing.assert_allclose(theta.numpy(), plain.numpy(), rtol=0, atol=1e-13)

    def run_w0(self, seed, **train_changes):
        problem, sp, cfg_pinn = setup(W0)
        model = pinn.Model(cfg_pinn, sp, seed)
        return model, pinn.train(model, sp, W0["train"] | train_changes, seed, validation(W0, problem))

    def test_same_seed_gives_the_same_loss_history(self):
        runs = [self.run_w0(seed)[1]["history"] for seed in (0, 0, 1)]
        self.assertEqual(sum(e["phase"] == "adam" for e in runs[0]), 20)
        a, b, c = ([e["loss"] for e in history] for history in runs)
        self.assertEqual(len(a), len(b))
        # Same CPU, thread count and float64 inputs, so the two runs repeat exactly; 1e-12 is the stated bound.
        np.testing.assert_allclose(a, b, rtol=0, atol=1e-12)
        self.assertGreater(np.max(np.abs(np.array(a[:20]) - np.array(c[:20]))), 1e-12)

    def test_nan_or_infinite_loss_raises(self):
        problem, sp, cfg_pinn = setup(W0)
        model = pinn.Model(cfg_pinn, sp, seed=0)
        with torch.no_grad():
            model.nets[0][0].weight[0, 0] = torch.nan
        with self.assertRaises(FloatingPointError):
            pinn.train(model, sp, W0["train"], 0, validation(W0, problem))
        weights = W0["train"]["weights"] | {"pde": float("inf")}
        with self.assertRaises(FloatingPointError):
            pinn.train(pinn.Model(cfg_pinn, sp, seed=0), sp, W0["train"] | {"weights": weights}, 0,
                       validation(W0, problem))

    def test_train_takes_no_held_out_data_and_returns_only_a_stop_reason(self):
        self.assertEqual(
            list(inspect.signature(pinn.train).parameters), ["model", "sp", "cfg_train", "seed", "val", "on_check"]
        )
        cases = {
            "budget_done": {},
            "lbfgs_converged": {"tolerance_grad": 1e30},
            "optimizer_stalled": {"tolerance_change": 1e30},
            "stopped": {"budget_s": 0.0},
        }
        results = {reason: self.run_w0(0, adam_steps=2, **changes)[1] for reason, changes in cases.items()}
        problem, sp, cfg_pinn = setup(W1)
        G = problems.output_grid(W1, problem)
        # W1 has no exact solution; a constant reference only exercises the training path.
        val = validation(W1, problem, refs=np.ones((W1["params"]["n_val"], len(G))))
        results["budget_done (W1-like)"] = pinn.train(pinn.Model(cfg_pinn, sp, 0), sp, W1["train"] | {"adam_steps": 2},
                                                      0, val)
        for case, result in results.items():
            with self.subTest(case=case):
                self.assertEqual(set(result), {"history", "stop_reason", "phase_s", "val_error"})
                self.assertIn(result["stop_reason"], STOP_REASONS)
                self.assertEqual(result["stop_reason"], case.split()[0])

    def test_every_history_entry_has_a_rising_elapsed_time(self):
        _, result = self.run_w0(0)
        elapsed = [e["elapsed_s"] for e in result["history"]]
        self.assertGreater(elapsed[0], 0)
        self.assertEqual(elapsed, sorted(elapsed))
        self.assertLessEqual(elapsed[-1], sum(result["phase_s"].values()))

    def test_on_check_is_called_after_each_validation_check_and_can_add_fields(self):
        problem, sp, cfg_pinn = setup(W0)
        seen = []

        def on_check(entry):
            seen.append(entry)
            entry["count"] = len(seen)

        result = pinn.train(pinn.Model(cfg_pinn, sp, 0), sp, W0["train"], 0, validation(W0, problem), on_check)
        checks = [e for e in result["history"] if "val_error" in e]
        t = W0["train"]
        self.assertEqual(sum(e["phase"] == "adam" for e in checks), t["adam_steps"] // t["val_every"])
        self.assertGreater(sum(e["phase"] == "lbfgs" for e in checks), 1)
        self.assertEqual([id(e) for e in seen], [id(e) for e in checks])
        self.assertEqual([e["count"] for e in checks], list(range(1, len(checks) + 1)))

    def test_returns_the_model_with_the_lowest_validation_error_seen_in_lbfgs(self):
        problem, sp, cfg_pinn = setup(W0)
        model = pinn.Model(cfg_pinn, sp, seed=0)
        val = validation(W0, problem)
        Xq = pinn.query_input(val["coords_m"], sp)
        # References equal to the untrained model's output: its validation error is 0 and any L-BFGS step raises it.
        p_mm = problems.p_from_h(val["h"], problem) * 1e3
        theta = pinn.deploy(model, Xq)
        val["rise_k"] = np.array([pinn.rise_k(theta(p).numpy(), problem) for p in p_mm])
        start = copy.deepcopy(model.state_dict())
        result = pinn.train(model, sp, W0["train"] | {"adam_steps": 0}, 0, val)
        errors = [e["val_error"] for e in result["history"] if e["phase"] == "lbfgs"]
        self.assertGreater(max(errors), 0.0)
        self.assertEqual(result["val_error"], min(errors))
        self.assertEqual(result["val_error"], 0.0)
        for key, value in model.state_dict().items():
            self.assertTrue(torch.equal(value, start[key]), key)

    def test_training_stops_at_its_target_and_keeps_the_best_model_of_all_checks(self):
        problem, sp, cfg_pinn = setup(W0)
        val = validation(W0, problem)
        cfg = W0["train"] | {"adam_steps": 60, "val_every": 5, "lbfgs_max_iter": 0, "lbfgs_max_eval": 1, "lr": 3e-2}

        def run(**keys):
            model = pinn.Model(cfg_pinn, sp, seed=0)
            result = pinn.train(model, sp, cfg | keys, 0, val)
            theta = pinn.deploy(model, pinn.query_input(val["coords_m"], sp))
            p_mm = problems.p_from_h(val["h"], problem) * pinn.MM_PER_M
            final = max(evaluate.errors(lambda p: pinn.rise_k(theta(p).numpy(), problem), p_mm, val["rise_k"]))
            return result, [e["val_error"] for e in result["history"] if "val_error" in e], final

        plain, errors, final = run()
        self.assertEqual(final, errors[-1])
        # With such a learning rate the last state is not the best one, so this case can tell the two apart.
        self.assertGreater(errors[-1], min(errors))
        best, same, final = run(keep_best=True)
        self.assertEqual(same, errors)
        self.assertEqual((best["val_error"], final), (min(errors), min(errors)))
        # A target that only the first k checks miss: the run ends at the second check in a row that meets it.
        target = sorted(errors)[len(errors) // 2]
        met = [e <= target for e in errors]
        end = next(i for i in range(1, len(met)) if met[i - 1] and met[i])
        early, seen, _ = run(keep_best=True, stop_error=target, stop_checks=2)
        self.assertEqual(early["stop_reason"], "target_met")
        self.assertEqual(sum("val_error" in e and e["phase"] == "adam" for e in early["history"]), end + 1)
        self.assertEqual(early["val_error"], min(errors[: end + 1]))
        self.assertEqual(run(stop_error=0.0, stop_checks=2)[1], errors)

    def test_a_seeded_100_step_run_lowers_the_loss(self):
        problem, sp, cfg_pinn = setup(W0)
        model = pinn.Model(cfg_pinn, sp, seed=0)
        pts = pinn.sample(sp, W0["train"]["lbfgs_points"], uniform(sp, 6))
        weights = W0["train"]["weights"]

        def loss():
            return sum(weights[key] * torch.mean(r**2) for key, r in pinn.residuals(model.jet, pts, sp).items()).item()

        before = loss()
        pinn.train(model, sp, W0["train"] | {"adam_steps": 100}, 0, validation(W0, problem))
        self.assertLess(loss(), before)


if __name__ == "__main__":
    unittest.main()
