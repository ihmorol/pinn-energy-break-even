"""Parametric PINN for W0 and W1: model, residuals, Adam then L-BFGS training, batched queries."""

import copy
import functools
import time

import numpy as np
import torch

from pinn_energy_break_even import evaluate, problems

MM_PER_M = 1e3


def scaled(problem, cfg_pinn):
    """The problem in network units (model-equations Sec. 3): lengths and p in mm, κ (L,), s (S,), as config tensors.

    Optional [pinn] split_z_m (heights in m) adds per_layer network splits where k does not change, such as the
    faces of a heat layer; from here on each part between splits counts as a layer with its own network.
    Optional query_dtype is the precision of a query (training keeps dtype), and query_chunk the points per pass on a
    CPU, where a small pass stays in the cache.
    """
    for key, options in (("interface", ("single", "per_layer")), ("sides", ("loss", "transform"))):
        if cfg_pinn[key] not in options:
            raise ValueError(f"[pinn] {key} = {cfg_pinn[key]!r}, expected one of {options}")
    layer_z, split = problem["layer_z_m"], np.asarray(cfg_pinn.get("split_z_m", []), dtype=float)
    if split.size and (cfg_pinn["interface"] != "per_layer" or np.any((split <= layer_z[0]) | (split >= layer_z[-1]))):
        raise ValueError(f"[pinn] split_z_m = {split.tolist()} needs interface = 'per_layer' and heights inside")
    z = np.union1d(layer_z, split)
    k = problem["k_w_per_mk"][np.searchsorted(layer_z[1:-1], (z[:-1] + z[1:]) / 2, side="right")]
    k_ref, src, size_m = cfg_pinn["k_ref_w_per_mk"], problem["sources"], problem["size_m"]
    # With insulated sides, sources over the whole x-y area leave θ free of x and y (W0), so z is the only coordinate.
    flat = np.all(src[:, [0, 2]] == 0) and np.all(src[:, [1, 3]] == size_m[:2])
    cols = [2] if flat else [0, 1, 2]
    # Rows (top, bottom), columns (min, max); the largest p comes from the smallest h.
    p_box = np.sort(problems.p_from_h(problem["h_box"].T, problem).T * MM_PER_M, axis=1)
    coords = np.stack([np.zeros(len(cols)), size_m[cols] * MM_PER_M], axis=1)
    tensor = functools.partial(torch.as_tensor, dtype=getattr(torch, cfg_pinn["dtype"]), device=cfg_pinn["device"])
    return {
        "problem": problem,
        "interface": cfg_pinn["interface"],
        "sides": cfg_pinn["sides"],
        "side_transform": len(cols) == 3 and cfg_pinn["sides"] == "transform",
        "query_dtype": getattr(torch, cfg_pinn.get("query_dtype", cfg_pinn["dtype"])),
        "query_chunk": cfg_pinn.get("query_chunk") if cfg_pinn["device"] == "cpu" else None,
        "zc": len(cols) - 1,
        "bounds": tensor(np.vstack([coords, p_box])),
        "layer_z_mm": tensor(z * MM_PER_M),
        "kappa": tensor(k / k_ref),
        "src_lo": tensor(src[:, 0:6:2][:, cols] * MM_PER_M),
        "src_hi": tensor(src[:, 1:6:2][:, cols] * MM_PER_M),
        "s": tensor(src[:, 6] / MM_PER_M**2 / (k_ref * problem["dt_ref_k"])),
    }


def rise_k(theta, problem):
    """Temperature rise in K from θ of any shape; the only place θ is converted to kelvin."""
    return theta * problem["dt_ref_k"]


def _layer(z_mm, layer_z_mm):
    """Layer index (B,) of each height in mm; a point exactly on an interface takes the layer above."""
    return torch.searchsorted(layer_z_mm[1:-1], z_mm.detach().contiguous(), right=True)


def _normalized(X, lo, hi, side_transform):
    """Network input in [-1, 1] from X (B, c) in mm, whose first columns are the coordinates."""
    unit = (X - lo) / (hi - lo)
    Xn = 2 * unit - 1
    if side_transform:
        # -cos(π t) also maps [0, 1] to [-1, 1] and has zero slope at both ends, so ∂θ/∂x = ∂θ/∂y = 0 on the sides.
        Xn = torch.cat([-torch.cos(torch.pi * unit[:, :2]), Xn[:, 2:]], dim=1)
    return Xn


class Model(torch.nn.Module):
    """θ from inputs (B, d) in mm: (z, p_top, p_bot) for W0, (x, y, z, p_top, p_bot) for W1."""

    def __init__(self, cfg_pinn, sp, seed):
        super().__init__()
        bounds = sp["bounds"]
        gen = torch.Generator(bounds.device).manual_seed(seed)
        sizes = [len(bounds)] + [cfg_pinn["width"]] * cfg_pinn["depth"] + [1]
        self.nets = torch.nn.ModuleList()
        for _ in range(len(sp["kappa"]) if sp["interface"] == "per_layer" else 1):
            layers = []
            for n_in, n_out in zip(sizes[:-1], sizes[1:]):
                linear = torch.nn.Linear(n_in, n_out, dtype=bounds.dtype, device=bounds.device)
                torch.nn.init.xavier_normal_(linear.weight, generator=gen)
                torch.nn.init.zeros_(linear.bias)
                layers += [linear, getattr(torch.nn, cfg_pinn["activation"])()]
            self.nets.append(torch.nn.Sequential(*layers[:-1]))
        self.register_buffer("lo", bounds[:, 0])
        self.register_buffer("hi", bounds[:, 1])
        self.register_buffer("layer_z_mm", sp["layer_z_mm"])
        self.zc = sp["zc"]
        self.side_transform = sp["side_transform"]
        if cfg_pinn["activation"] != "Tanh":
            raise ValueError(f"[pinn] activation = {cfg_pinn['activation']!r}; jet has the derivatives of Tanh only")

    def forward(self, X, layer=None):
        """θ (B, 1) at X (B, d); layer (B,) picks each row's network, otherwise the row's z picks it."""
        Xn = _normalized(X, self.lo, self.hi, self.side_transform)
        if len(self.nets) == 1:
            return self.nets[0](Xn)
        if layer is None:
            layer = _layer(X[:, self.zc], self.layer_z_mm)
        theta = Xn.new_empty((len(X), 1))
        for index, net in enumerate(self.nets):
            rows = layer == index
            theta[rows] = net(Xn[rows])
        return theta

    def jet(self, X, layer, laplacian):
        """θ (B,), its slopes (B, c) and, if asked, its Laplacian (B,) over the c coordinates in mm at X (B, d).

        The derivatives go forward through the layers with the value, and every layer network works in the same batch.
        One pass gives what nested autograd needs several for, so a training step on a GPU is a few hundred large
        operations and not several thousand small ones.
        """
        c, n_nets = self.zc + 1, len(self.nets)
        if n_nets > 1:
            # Slot (net, k) holds the k-th row of that network; short networks repeat row 0, which nothing reads.
            count = torch.bincount(layer, minlength=n_nets)
            order, size = torch.argsort(layer, stable=True), int(count.max())
            slot = layer[order] * size + torch.arange(len(X), device=X.device) - (torch.cumsum(count, 0) - count)[layer[order]]
            rows = torch.zeros(n_nets * size, dtype=torch.long, device=X.device).index_put_((slot,), order)
            back = torch.empty_like(order).index_put_((order,), slot)
            X = X[rows]
        unit, width = (X[:, :c] - self.lo[:c]) / (self.hi - self.lo)[:c], (self.hi - self.lo)[:c]
        slope, bend = (2 / width).expand(len(X), c), None
        if self.side_transform:
            # First and second derivative of -cos(π t) for x and y; z keeps the linear map.
            t = torch.pi * unit[:, :2]
            slope = torch.cat([torch.pi * torch.sin(t) / width[:2], slope[:, 2:]], dim=1)
            bend = torch.pi**2 * torch.cos(t) / width[:2] ** 2
        linears = [[m for m in net if isinstance(m, torch.nn.Linear)] for net in self.nets]
        weights = [torch.stack([m.weight for m in same]).mT for same in zip(*linears)]
        biases = [torch.stack([m.bias for m in same])[:, None] for same in zip(*linears)]
        shape = (n_nets, -1, len(self.lo))
        first = weights[0]
        value = _normalized(X, self.lo, self.hi, self.side_transform).view(shape) @ first + biases[0]
        # Channel i is ∂/∂x_i. The first layer sees x_i in one input only, so its slope is one row of the weights.
        d1 = slope.view(n_nets, -1, c).permute(2, 0, 1)[..., None] * first[:, :c].transpose(0, 1)[:, :, None]
        d2 = None
        if laplacian:
            d2 = bend.view(n_nets, -1, 2) @ first[:, :2] if bend is not None else torch.zeros_like(value)
        for w, b in zip(weights[1:], biases[1:]):
            a = torch.tanh(value)
            da = 1 - a * a
            if laplacian:
                d2 = (da * (d2 - 2 * a * (d1 * d1).sum(0))) @ w
            d1 = (da * d1) @ w
            value = a @ w + b
        out = [value.reshape(-1), d1.reshape(c, -1).T, d2.reshape(-1) if laplacian else None]
        return tuple(o if o is None or n_nets == 1 else o[back] for o in out)


def sample(sp, counts, draw):
    """Point sets (n, d) in mm with p in its box: interior (counts per layer), top, bottom, side_x, side_y, interface.

    draw(n) returns n rows (n, d) in [0, 1). Side sets exist only for W1 with sides = "loss", and the interface
    set only with interface = "per_layer" and more than one layer.
    """
    lo, hi, zc, z = sp["bounds"][:, 0], sp["bounds"][:, 1], sp["zc"], sp["layer_z_mm"]

    def rows(n, z0, z1):
        u = draw(n)
        X = lo + u * (hi - lo)
        X[:, zc] = z0 + u[:, zc] * (z1 - z0)
        return X

    pts = {
        "interior": torch.cat([rows(counts["interior"], a, b) for a, b in zip(z[:-1], z[1:])]),
        "top": rows(counts["top"], z[-1], z[-1]),
        "bottom": rows(counts["bottom"], z[0], z[0]),
    }
    if zc == 2 and sp["sides"] == "loss":
        for axis, key in ((0, "side_x"), (1, "side_y")):
            X = rows(counts["side"], z[0], z[-1])
            # Move each row to the nearer face of this axis.
            X[:, axis] = torch.where(X[:, axis] - lo[axis] < (hi[axis] - lo[axis]) / 2, lo[axis], hi[axis])
            pts[key] = X
    if sp["interface"] == "per_layer" and len(z) > 2:
        pts["interface"] = torch.cat([rows(counts["interface"], a, a) for a in z[1:-1]])
    return pts


def residuals(jet, pts, sp):
    """Residuals (n,) of model-equations Sec. 7 keyed pde, top, bottom, side, interface; jet is Model.jet or its like.

    All sets that need only first derivatives go through the network in one pass, because a GPU pays for every pass.
    """
    zc, kappa, z = sp["zc"], sp["kappa"], sp["layer_z_mm"]
    X = pts["interior"]
    layer = _layer(X[:, zc], z)
    coords = X[:, : zc + 1, None]
    source = ((sp["src_lo"].T <= coords) & (coords <= sp["src_hi"].T)).all(dim=1).to(X.dtype) @ sp["s"]
    r = {"pde": kappa[layer] * jet(X, layer, True)[2] + source}

    # (points, layer whose network and conductivity they use); an interface point appears once from each side.
    faces = {"top": (pts["top"], torch.full_like(pts["top"][:, 0], len(kappa) - 1, dtype=torch.long)),
             "bottom": (pts["bottom"], torch.zeros_like(pts["bottom"][:, 0], dtype=torch.long))}
    for key in ("side_x", "side_y"):
        if key in pts:
            faces[key] = pts[key], _layer(pts[key][:, zc], z)
    if "interface" in pts:
        above = _layer(pts["interface"][:, zc], z)
        faces["below"], faces["above"] = (pts["interface"], above - 1), (pts["interface"], above)
    theta, g, _ = jet(torch.cat([X for X, _ in faces.values()]), torch.cat([k for _, k in faces.values()]), False)
    sizes = [len(X) for X, _ in faces.values()]
    theta, g = dict(zip(faces, theta.split(sizes))), dict(zip(faces, g.split(sizes)))
    r["top"] = theta["top"] + pts["top"][:, -2] * g["top"][:, zc]
    r["bottom"] = theta["bottom"] - pts["bottom"][:, -1] * g["bottom"][:, zc]
    if "side_x" in pts:
        r["side"] = torch.cat([g["side_x"][:, 0], g["side_y"][:, 1]])
    if "interface" in pts:
        flux = kappa[above - 1] * g["below"][:, zc] - kappa[above] * g["above"][:, zc]
        r["interface"] = torch.cat([theta["below"] - theta["above"], flux])
    return r


def _grad_max(model):
    return float(torch.cat([p.grad.flatten() for p in model.parameters()]).abs().max())


def balanced(weights, terms, model, decay):
    """Loss weights moved towards equal gradient norms (Wang et al. 2021 and 2023), with the PDE weight kept at 1.

    A term whose gradient is small gets a larger weight: target_i = |grad pde| / |grad i|, averaged with decay.
    """
    parameters = list(model.parameters())
    norm = {}
    for key, term in terms.items():
        grads = torch.autograd.grad(term, parameters, retain_graph=True, allow_unused=True)
        norm[key] = float(torch.sqrt(sum((g**2).sum() for g in grads if g is not None)))
    target = {key: norm["pde"] / norm[key] if norm[key] else float("nan") for key in terms}
    if not np.isfinite(list(target.values())).all():
        raise FloatingPointError(f"loss-term gradient norms are {norm}")
    return {key: decay * weights[key] + (1 - decay) * target[key] for key in terms}


def train(model, sp, cfg_train, seed, val, on_check=None):
    """Adam, then L-BFGS on a fixed Sobol set; leaves the model at its best L-BFGS state by validation error.

    val holds h (n, 2) in W/(m² K), rise_k (n, M) reference rises in K on G, and coords_m (M, 3), the points of G.
    Every history entry holds elapsed_s, the time in s since training started, and terms, the mean squared residual of
    each loss term before its weight. A validation check adds val_errors, one per row of h, and val_error, the largest.
    on_check(entry), if given, is called after each validation check and may add fields to the entry.
    With balance_every in the config, the loss weights follow the gradient norms every so many Adam steps and stay fixed
    in L-BFGS; each check records them. Returns the history, the stop reason, the phase times in s and the best
    validation error. Raises
    FloatingPointError when the loss is NaN or infinite; the caller records that run as diverged.
    """
    cfg, bounds, problem = cfg_train, sp["bounds"], sp["problem"]
    adam_seed, sobol_seed = (int(s) for s in np.random.SeedSequence(seed).generate_state(2))
    gen = torch.Generator(bounds.device).manual_seed(adam_seed)
    sobol = torch.quasirandom.SobolEngine(len(bounds), scramble=True, seed=sobol_seed)
    Xq = query_input(val["coords_m"], sp)
    p_val = problems.p_from_h(val["h"], problem) * MM_PER_M
    history, weights, every = [], dict(cfg["weights"]), cfg.get("balance_every")

    def uniform(n):
        return torch.rand(n, len(bounds), generator=gen, dtype=bounds.dtype, device=bounds.device)

    def validate(entry):
        theta = deploy(model, Xq)
        # The largest error over the validation rows, the stricter of the two gate rules, picks the model.
        entry["val_errors"] = evaluate.errors(
            lambda p: rise_k(theta(p).cpu().numpy(), problem), p_val, val["rise_k"]).tolist()
        entry["val_error"], entry["weights"] = max(entry["val_errors"]), {key: weights[key] for key in entry["terms"]}

    def loss_of(pts):
        terms = {key: torch.mean(r**2) for key, r in residuals(model.jet, pts, sp).items()}
        loss = sum(weights[key] * term for key, term in terms.items())
        if not torch.isfinite(loss):
            raise FloatingPointError(f"training loss is {loss.item()}")
        return loss, terms

    def log(entry):
        entry["elapsed_s"] = time.perf_counter() - start
        history.append(entry)
        if on_check is not None and "val_error" in entry:
            on_check(entry)

    start, stop = time.perf_counter(), None
    adam = torch.optim.Adam(model.parameters(), lr=cfg["lr"])
    decay = torch.optim.lr_scheduler.LambdaLR(adam, lambda k: cfg["lr_decay_rate"] ** (k / cfg["lr_decay_steps"]))
    for step in range(cfg["adam_steps"]):
        if time.perf_counter() - start > cfg["budget_s"]:
            stop = "stopped"
            break
        adam.zero_grad()
        loss, terms = loss_of(sample(sp, cfg["points"], uniform))
        if every and step % every == 0:
            weights = balanced(weights, terms, model, cfg["balance_decay"])
            loss = sum(weights[key] * term for key, term in terms.items())
        loss.backward()
        # One read of all values, because each read makes a GPU wait.
        values = torch.stack([loss, *terms.values()]).tolist()
        entry = {"phase": "adam", "step": step, "loss": values[0], "grad_max": _grad_max(model),
                 "terms": dict(zip(terms, values[1:]))}
        if step % cfg["val_every"] == 0:
            validate(entry)
        log(entry)
        torch.nn.utils.clip_grad_norm_(model.parameters(), cfg["clip_norm"])
        adam.step()
        decay.step()
    # Reading the loss waits for the device, so this timer read follows the last step.
    adam_s = time.perf_counter() - start

    lbfgs = torch.optim.LBFGS(model.parameters(), history_size=cfg["lbfgs_history"], line_search_fn="strong_wolfe",
                              tolerance_grad=cfg["tolerance_grad"], tolerance_change=cfg["tolerance_change"])
    state = lbfgs.state[next(model.parameters())]
    fixed = sample(sp, cfg["lbfgs_points"], lambda n: sobol.draw(n, dtype=bounds.dtype).to(bounds.device))
    best_error, best_state = np.inf, None

    def evaluate_fixed():
        lbfgs.zero_grad()
        loss, terms = loss_of(fixed)
        loss.backward()
        return loss, terms

    def closure():
        return evaluate_fixed()[0]

    def check():
        nonlocal best_error, best_state
        # One extra evaluation per check gives the loss and gradient at the current state for the record.
        loss, terms = evaluate_fixed()
        entry = {"phase": "lbfgs", "step": state.get("n_iter", 0), "loss": loss.item(), "grad_max": _grad_max(model),
                 "terms": {key: term.item() for key, term in terms.items()}}
        validate(entry)
        log(entry)
        if entry["val_error"] < best_error:
            best_error, best_state = entry["val_error"], copy.deepcopy(model.state_dict())
        return entry

    check()
    while stop is None:
        n_iter, n_eval = state.get("n_iter", 0), state.get("func_evals", 0)
        if n_iter >= cfg["lbfgs_max_iter"] or n_eval >= cfg["lbfgs_max_eval"]:
            stop = "budget_done"
        elif time.perf_counter() - start > cfg["budget_s"]:
            stop = "stopped"
        else:
            want = min(cfg["val_every"], cfg["lbfgs_max_iter"] - n_iter)
            lbfgs.param_groups[0].update(max_iter=want, max_eval=cfg["lbfgs_max_eval"] - n_eval)
            lbfgs.step(closure)
            entry = check()
            # Fewer iterations than asked, with evaluations left, means L-BFGS met one of its tolerances.
            # shortcut: a stall on a chunk's last iteration shows a chunk later (never with val_every = 1), fix if the
            # pilot needs val_every = 1.
            if state["n_iter"] - n_iter < want and state["func_evals"] < cfg["lbfgs_max_eval"]:
                stop = "lbfgs_converged" if entry["grad_max"] <= cfg["tolerance_grad"] else "optimizer_stalled"
    model.load_state_dict(best_state)
    phase_s = {"adam": adam_s, "lbfgs": time.perf_counter() - start - adam_s}
    return {"history": history, "stop_reason": stop, "phase_s": phase_s, "val_error": best_error}


def query_input(coords_m, sp):
    """What a query needs for fixed points coords_m (M, 3) in m, built once: network inputs grouped by layer network."""
    lo, hi, zc = sp["bounds"][:, 0], sp["bounds"][:, 1], sp["zc"]
    X = torch.as_tensor(coords_m[:, 2 - zc :] * MM_PER_M, dtype=lo.dtype, device=lo.device)
    split = sp["interface"] == "per_layer" and len(sp["layer_z_mm"]) > 2
    layer = _layer(X[:, zc], sp["layer_z_mm"]) if split else torch.zeros(len(X), dtype=torch.long, device=X.device)
    order = torch.argsort(layer, stable=True)
    Xn = _normalized(X, lo[: zc + 1], hi[: zc + 1], sp["side_transform"])[order].to(sp["query_dtype"])
    groups = Xn.split(torch.bincount(layer).tolist())
    return {
        "blocks": [(net, b) for net, g in enumerate(groups) if len(g) for b in g.split(sp["query_chunk"] or len(g))],
        # Puts the answers back in the order of coords_m; one network keeps that order anyway.
        "back": torch.argsort(order) if split else None,
        "p_lo": lo[-2:],
        "p_hi": hi[-2:],
    }


def deploy(model, q):
    """θ (M,) at the points of q for p = (p_top, p_bot) in mm, as a function; copies the weights in the query dtype."""
    dtype = q["blocks"][0][1].dtype
    nets = copy.deepcopy(model.nets).to(dtype).requires_grad_(False)

    def theta(p):
        with torch.inference_mode():
            p = torch.as_tensor(p, dtype=q["p_lo"].dtype, device=q["p_lo"].device)
            pn = (2 * ((p - q["p_lo"]) / (q["p_hi"] - q["p_lo"])) - 1).to(dtype)
            out = torch.cat([nets[i](torch.cat([b, pn.expand(len(b), 2)], dim=1)) for i, b in q["blocks"]])[:, 0]
            return out if q["back"] is None else out[q["back"]]

    return theta
