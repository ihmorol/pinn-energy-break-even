"""Parametric PINN for W0 and W1: model, residual and energy loss, Adam then L-BFGS training, batched queries."""

import copy
import functools
import time

import numpy as np
import torch

from pinn_energy_break_even import classical, evaluate, problems

MM_PER_M = 1e3


def scaled(problem, cfg_pinn):
    """The problem in network units (model-equations Sec. 3): lengths and p in mm, κ (L,), s (S,), as config tensors.

    Optional [pinn] split_z_m (heights in m) adds per_layer network splits where k does not change, such as the
    faces of a heat layer; from here on each part between splits counts as a layer with its own network.
    With mean_part, the network learns only the rise minus its closed-form mean over x and y (problems.lateral_mean).
    That mean meets every face and interface condition, so only the source in the PDE residual changes.
    With sides = "transform", x and y enter as cosines cos(m π x / size), m = 1 to cosines (1 by default), which have no
    slope at the insulated sides. With layer_inputs, z enters as one clamped coordinate per layer, so that one network
    is continuous and can still bend at every interface; only the energy loss may use it, as it needs no flux terms.
    output_scale (1 by default) is the size of θ that a network output of 1 stands for.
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
    if cfg_pinn.get("layer_inputs") and cfg_pinn["interface"] != "single":
        raise ValueError("[pinn] layer_inputs needs interface = 'single'")
    # With insulated sides, sources over the whole x-y area leave θ free of x and y (W0), so z is the only coordinate.
    flat = np.all(src[:, [0, 2]] == 0) and np.all(src[:, [1, 3]] == size_m[:2])
    cols = [2] if flat else [0, 1, 2]
    # Rows (top, bottom), columns (min, max); the largest p comes from the smallest h.
    p_box = np.sort(problems.p_from_h(problem["h_box"].T, problem).T * MM_PER_M, axis=1)
    coords = np.stack([np.zeros(len(cols)), size_m[cols] * MM_PER_M], axis=1)
    s = src[:, 6] / MM_PER_M**2 / (k_ref * problem["dt_ref_k"])
    area = (src[:, 1] - src[:, 0]) * (src[:, 3] - src[:, 2]) / (size_m[0] * size_m[1])
    tensor = functools.partial(torch.as_tensor, dtype=getattr(torch, cfg_pinn["dtype"]), device=cfg_pinn["device"])
    return {
        "problem": problem,
        "interface": cfg_pinn["interface"],
        "sides": cfg_pinn["sides"],
        "cosines": cfg_pinn.get("cosines", 1) if len(cols) == 3 and cfg_pinn["sides"] == "transform" else 0,
        "layer_inputs": cfg_pinn.get("layer_inputs", False),
        "output_scale": cfg_pinn.get("output_scale", 1.0),
        "query_dtype": getattr(torch, cfg_pinn.get("query_dtype", cfg_pinn["dtype"])),
        "query_chunk": cfg_pinn.get("query_chunk") if cfg_pinn["device"] == "cpu" else None,
        "zc": len(cols) - 1,
        "bounds": tensor(np.vstack([coords, p_box])),
        "layer_z_mm": tensor(z * MM_PER_M),
        "kappa": tensor(k / k_ref),
        "src_lo": tensor(src[:, 0:6:2][:, cols] * MM_PER_M),
        "src_hi": tensor(src[:, 1:6:2][:, cols] * MM_PER_M),
        "s": tensor(s),
        # Mean of each source over x and y, which the closed-form part takes out of the PDE residual.
        "s_mean": tensor(s * area if cfg_pinn.get("mean_part") else 0 * s),
        "mean_part": cfg_pinn.get("mean_part", False),
    }


def rise_k(theta, problem):
    """Temperature rise in K from θ of any shape; the only place θ is converted to kelvin."""
    return theta * problem["dt_ref_k"]


def _layer(z_mm, layer_z_mm):
    """Layer index (B,) of each height in mm; a point exactly on an interface takes the layer above."""
    return torch.searchsorted(layer_z_mm[1:-1], z_mm.detach().contiguous(), right=True)


def _inputs(X, sp, layer=None):
    """Network inputs (B, f), each in [-1, 1], from X (B, k) in mm: the c coordinates, then p if X has it.

    With layer (B,), also their slopes (c, B, f) and the sum of their second derivatives over the coordinates (B, f).
    """
    c, k = sp["zc"] + 1, X.shape[1]
    lo, width = sp["bounds"][:k, 0], (sp["bounds"][:, 1] - sp["bounds"][:, 0])[:k]
    unit, parts = (X - lo) / width, []
    for i in range(k):
        u = unit[:, i : i + 1]
        if i < sp["zc"] and sp["cosines"]:
            m = torch.pi * torch.arange(1, sp["cosines"] + 1, dtype=X.dtype, device=X.device)
            parts.append((i, -torch.cos(m * u), m * torch.sin(m * u) / width[i], m**2 * torch.cos(m * u) / width[i] ** 2))
        elif i == sp["zc"] and sp["layer_inputs"]:
            z, thick = sp["layer_z_mm"], torch.diff(sp["layer_z_mm"])
            own = 0 if layer is None else torch.nn.functional.one_hot(layer, len(thick)) * 2 / thick
            parts.append((i, 2 * ((X[:, i : i + 1] - z[:-1]) / thick).clamp(0, 1) - 1, own, 0))
        else:
            parts.append((i, 2 * u - 1, 2 / width[i], 0))
    F = torch.cat([part[1] for part in parts], dim=1)
    if layer is None:
        return F
    slopes, bends, at = torch.zeros(c, *F.shape, dtype=F.dtype, device=F.device), torch.zeros_like(F), 0
    for i, f, d1, d2 in parts:
        if i < c:
            slopes[i, :, at : at + f.shape[1]], bends[:, at : at + f.shape[1]] = d1, d2
        at += f.shape[1]
    return F, slopes, bends


class Model(torch.nn.Module):
    """θ from inputs (B, d) in mm: (z, p_top, p_bot) for W0, (x, y, z, p_top, p_bot) for W1."""

    def __init__(self, cfg_pinn, sp, seed):
        super().__init__()
        bounds = sp["bounds"]
        gen = torch.Generator(bounds.device).manual_seed(seed)
        self.sp = sp
        sizes = [_inputs(bounds.T, sp).shape[1]] + [cfg_pinn["width"]] * cfg_pinn["depth"] + [1]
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
        if cfg_pinn["activation"] != "Tanh":
            raise ValueError(f"[pinn] activation = {cfg_pinn['activation']!r}; jet has the derivatives of Tanh only")

    def forward(self, X, layer=None):
        """θ (B, 1) at X (B, d); layer (B,) picks each row's network, otherwise the row's z picks it."""
        Xn = _inputs(X, self.sp)
        if len(self.nets) == 1:
            return self.sp["output_scale"] * self.nets[0](Xn)
        if layer is None:
            layer = _layer(X[:, self.zc], self.layer_z_mm)
        theta = Xn.new_empty((len(X), 1))
        for index, net in enumerate(self.nets):
            rows = layer == index
            theta[rows] = net(Xn[rows])
        return self.sp["output_scale"] * theta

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
            X, layer = X[rows], layer[rows]
        linears = [[m for m in net if isinstance(m, torch.nn.Linear)] for net in self.nets]
        weights = [torch.stack([m.weight for m in same]).mT for same in zip(*linears)]
        biases = [torch.stack([m.bias for m in same])[:, None] for same in zip(*linears)]
        F, slopes, bends = (v.view(*v.shape[:-2], n_nets, -1, v.shape[-1]) for v in _inputs(X, self.sp, layer))
        value, d1 = F @ weights[0] + biases[0], slopes @ weights[0]
        d2 = bends @ weights[0] if laplacian else None
        for w, b in zip(weights[1:], biases[1:]):
            a = torch.tanh(value)
            da = 1 - a * a
            if laplacian:
                d2 = (da * (d2 - 2 * a * (d1 * d1).sum(0))) @ w
            d1 = (da * d1) @ w
            value = a @ w + b
        out = [value.reshape(-1), d1.reshape(c, -1).T, d2.reshape(-1) if laplacian else None]
        return tuple(None if o is None else self.sp["output_scale"] * (o if n_nets == 1 else o[back]) for o in out)


def sample(sp, counts, draw):
    """Point sets (n, d) in mm with p in its box: interior (counts per layer), top, bottom, side_x, side_y, interface.

    draw(n) returns n rows (n, d) in [0, 1). Side sets exist only for W1 with sides = "loss", and the interface
    set only with interface = "per_layer" and more than one layer. With counts["source"], for the energy loss, also
    source, that many points inside each source, and spread, the same heights and p with new x and y over the chip.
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
    if "source" in counts:
        n, box_lo, box_hi = counts["source"], sp["src_lo"], sp["src_hi"]
        j = torch.arange(len(box_lo), device=lo.device).repeat_interleave(n)
        u, other = draw(len(j)), draw(len(j))
        X = lo + u * (hi - lo)
        X[:, :3] = box_lo[j] + u[:, :3] * (box_hi - box_lo)[j]
        pts["source"], pts["spread"] = X, torch.cat([(lo + other * (hi - lo))[:, :2], X[:, 2:]], dim=1)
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
    inside = (sp["src_lo"].T <= coords) & (coords <= sp["src_hi"].T)
    source = inside.all(dim=1).to(X.dtype) @ sp["s"] - inside[:, zc].to(X.dtype) @ sp["s_mean"]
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


def energy(model, pts, sp):
    """Parts of the energy whose minimum over all functions is the solution, for points from sample with a source count.

    E(θ) = ∫ κ/2 |∇θ|² - s θ dV + ∫ κ/(2 p) θ² dA over the cooled faces. The insulated sides, the Robin conditions and
    the flux at the interfaces hold at the minimum by themselves, so there are no terms to weigh against each other. It
    needs first derivatives only, so a jump of s at the edge of a source is no obstacle for a smooth network.
    """
    if sp["zc"] != 2 or sp["interface"] != "single" or not sp["cosines"]:
        raise ValueError("the energy loss needs a 3D problem, interface = 'single' and sides = 'transform'")
    kappa, z = sp["kappa"], sp["layer_z_mm"]
    size = sp["bounds"][:2, 1] - sp["bounds"][:2, 0]
    layer = torch.arange(len(kappa), device=z.device).repeat_interleave(len(pts["interior"]) // len(kappa))
    slopes = model.jet(pts["interior"], layer, False)[1]
    density = (kappa[layer] / 2 * (slopes**2).sum(1)).view(len(kappa), -1).mean(1)
    sets = [pts[key] for key in ("source", "spread", "top", "bottom")]
    inside, spread, top, bottom = model(torch.cat(sets))[:, 0].split([len(X) for X in sets])
    if sp["mean_part"]:
        # The closed-form part already carries the mean of each source over x and y.
        inside = inside - spread
    power = sp["s"] * (sp["src_hi"] - sp["src_lo"]).prod(1)
    faces = (kappa[-1] / pts["top"][:, -2] * top**2).mean() + (kappa[0] / pts["bottom"][:, -1] * bottom**2).mean()
    return {
        "conduction": size.prod() * density @ torch.diff(z),
        "source": -power @ inside.view(len(power), -1).mean(1),
        "cooling": size.prod() / 2 * faces,
    }


def train(model, sp, cfg_train, seed, val, on_check=None):
    """Adam, then L-BFGS on a fixed Sobol set; leaves the model at its best L-BFGS state by validation error.

    Optional keys of cfg_train: with keep_best the best state of the Adam checks counts too. With stop_error the training
    ends as soon as stop_checks validation checks in a row are at or below it (stop reason "target_met"), so the PINN
    does no more work than its target needs, as the error-matched classical solver.

    val holds h (n, 2) in W/(m² K), rise_k (n, M) reference rises in K on G, and coords_m (M, 3), the points of G.
    Every history entry holds elapsed_s, the time in s since training started, and terms, the parts of
    the energy or the mean squared residual of each term before its weight. A validation check adds val_errors, one per row of h, and val_error, the largest.
    on_check(entry), if given, is called after each validation check and may add fields to the entry.
    loss = "energy" in the config takes the energy as the loss, whose parts have no weights; the default is the weighted
    sum of the squared residuals. Returns the history, the stop reason, the phase times in s and the best validation
    error. Raises
    FloatingPointError when the loss is NaN or infinite; the caller records that run as diverged.
    """
    cfg, bounds, problem = cfg_train, sp["bounds"], sp["problem"]
    adam_seed, sobol_seed = (int(s) for s in np.random.SeedSequence(seed).generate_state(2))
    gen = torch.Generator(bounds.device).manual_seed(adam_seed)
    sobol = torch.quasirandom.SobolEngine(len(bounds), scramble=True, seed=sobol_seed)
    Xq = query_input(val["coords_m"], sp)
    p_val = problems.p_from_h(val["h"], problem) * MM_PER_M
    history, by_energy = [], cfg.get("loss", "residual") == "energy"
    if sp["layer_inputs"] and not by_energy:
        raise ValueError("[pinn] layer_inputs needs [train] loss = 'energy': the residuals have no flux term inside a net")

    def uniform(n):
        return torch.rand(n, len(bounds), generator=gen, dtype=bounds.dtype, device=bounds.device)

    def validate(entry):
        theta = deploy(model, Xq)
        # The largest error over the validation rows, the stricter of the two gate rules, picks the model.
        entry["val_errors"] = evaluate.errors(
            lambda p: rise_k(theta(p).cpu().numpy(), problem), p_val, val["rise_k"]).tolist()
        entry["val_error"] = max(entry["val_errors"])

    def loss_of(pts):
        if by_energy:
            terms = energy(model, pts, sp)
            loss = sum(terms.values())
        else:
            terms = {key: torch.mean(r**2) for key, r in residuals(model.jet, pts, sp).items()}
            loss = sum(cfg["weights"][key] * term for key, term in terms.items())
        if not torch.isfinite(loss):
            raise FloatingPointError(f"training loss is {loss.item()}")
        return loss, terms

    def log(entry):
        entry["elapsed_s"] = time.perf_counter() - start
        history.append(entry)
        if on_check is not None and "val_error" in entry:
            on_check(entry)

    best_error, best_state, in_a_row = np.inf, None, 0

    def keep(entry):
        nonlocal best_error, best_state
        if entry["val_error"] < best_error:
            best_error, best_state = entry["val_error"], copy.deepcopy(model.state_dict())

    start, stop = time.perf_counter(), None
    adam = torch.optim.Adam(model.parameters(), lr=cfg["lr"])
    decay = torch.optim.lr_scheduler.LambdaLR(adam, lambda k: cfg["lr_decay_rate"] ** (k / cfg["lr_decay_steps"]))
    for step in range(cfg["adam_steps"]):
        if time.perf_counter() - start > cfg["budget_s"]:
            stop = "stopped"
            break
        adam.zero_grad()
        loss, terms = loss_of(sample(sp, cfg["points"], uniform))
        loss.backward()
        # One read of all values, because each read makes a GPU wait.
        values = torch.stack([loss, *terms.values()]).tolist()
        entry = {"phase": "adam", "step": step, "loss": values[0], "grad_max": _grad_max(model),
                 "terms": dict(zip(terms, values[1:]))}
        if step % cfg["val_every"] == 0:
            validate(entry)
            if cfg.get("keep_best"):
                keep(entry)
            in_a_row = in_a_row + 1 if entry["val_error"] <= cfg.get("stop_error", -1.0) else 0
        log(entry)
        if "stop_error" in cfg and in_a_row >= cfg["stop_checks"]:
            # The step of this check is not taken, so the model is still the one that was checked.
            stop = "target_met"
            break
        torch.nn.utils.clip_grad_norm_(model.parameters(), cfg["clip_norm"])
        adam.step()
        decay.step()
    # Reading the loss waits for the device, so this timer read follows the last step.
    adam_s = time.perf_counter() - start

    lbfgs = torch.optim.LBFGS(model.parameters(), history_size=cfg["lbfgs_history"], line_search_fn="strong_wolfe",
                              tolerance_grad=cfg["tolerance_grad"], tolerance_change=cfg["tolerance_change"])
    state = lbfgs.state[next(model.parameters())]
    fixed = sample(sp, cfg["lbfgs_points"], lambda n: sobol.draw(n, dtype=bounds.dtype).to(bounds.device))

    def evaluate_fixed():
        lbfgs.zero_grad()
        loss, terms = loss_of(fixed)
        loss.backward()
        return loss, terms

    def closure():
        return evaluate_fixed()[0]

    def check():
        # One extra evaluation per check gives the loss and gradient at the current state for the record.
        loss, terms = evaluate_fixed()
        entry = {"phase": "lbfgs", "step": state.get("n_iter", 0), "loss": loss.item(), "grad_max": _grad_max(model),
                 "terms": {key: term.item() for key, term in terms.items()}}
        validate(entry)
        log(entry)
        keep(entry)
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
    Xn = _inputs(X, sp)[order].to(sp["query_dtype"])
    groups = Xn.split(torch.bincount(layer).tolist())
    mean = None
    if sp["mean_part"]:
        flux, *parts = problems.lateral_mean(coords_m[:, 2], sp["problem"])
        k, dt = sp["problem"]["k_w_per_mk"], sp["problem"]["dt_ref_k"]
        resistance, drop = (torch.as_tensor(v / dt, dtype=sp["query_dtype"], device=lo.device) for v in parts)

        def mean(p_mm):
            h_top, h_bot = np.array([k[-1], k[0]]) * MM_PER_M / np.asarray(p_mm, dtype=float)
            f = float(flux((h_top, h_bot)))
            return f / (h_bot * dt) + f * resistance - drop

    return {
        "mean": mean,
        "scale": sp["output_scale"],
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
    # The coordinates do not change between queries, so their share of the first layer is computed once.
    started = [(nets[i], b @ nets[i][0].weight[:, :-2].T + nets[i][0].bias) for i, b in q["blocks"]]

    def theta(p):
        with torch.inference_mode():
            mean = 0 if q["mean"] is None else q["mean"](torch.as_tensor(p).cpu())
            p = torch.as_tensor(p, dtype=q["p_lo"].dtype, device=q["p_lo"].device)
            pn = (2 * ((p - q["p_lo"]) / (q["p_hi"] - q["p_lo"])) - 1).to(dtype)
            out = torch.cat([net[1:](first + net[0].weight[:, -2:] @ pn) for net, first in started])[:, 0]
            return mean + q["scale"] * (out if q["back"] is None else out[q["back"]])

    return theta


def _on_cpu(model, q):
    """The network of deploy for one small set of points, in NumPy: f(p in mm) -> θ (M,) without its closed-form mean.

    Torch spends more time starting each operation than computing it when a query has a few hundred points.
    """
    [(net, first)] = q["blocks"]
    layers = [m for m in model.nets[net] if isinstance(m, torch.nn.Linear)]
    dtype = first.numpy().dtype
    weights = [m.weight.detach().numpy().T.astype(dtype) for m in layers]
    biases = [m.bias.detach().numpy().astype(dtype) for m in layers]
    # As in deploy: the share of the coordinates in the first layer does not change between queries.
    started = first.numpy() @ weights[0][:-2] + biases[0]
    lo, hi = q["p_lo"].numpy(), q["p_hi"].numpy()

    def theta(p):
        a = np.tanh(started + (2 * ((p - lo) / (hi - lo)) - 1).astype(dtype) @ weights[0][-2:])
        for w, b in zip(weights[1:-1], biases[1:-1]):
            a = np.tanh(a @ w + b)
        return q["scale"] * (a @ weights[-1] + biases[-1])[:, 0]

    return theta


def answer(model, sp, G, cfg_pinn):
    """A query as the gate, the sweep and the trials run it: f(h) -> rise (M,) in K on G, in host memory.

    Without [pinn] query_cells the network is evaluated at every point of G. With query_cells (3,) it is evaluated at the
    cell centres of that grid, and classical.interpolation fills G with [pinn] query_fill, exactly as the classical
    solver fills G from its own cells. With fill_on = "device" that last step runs where the network runs, otherwise on
    the CPU. On a CPU a one-network model runs in NumPy, which gives the same values with less overhead.
    """
    problem, cells = sp["problem"], cfg_pinn.get("query_cells")
    if cells is None:
        theta = deploy(model, query_input(G, sp))
        return lambda h: rise_k(theta(problems.p_from_h(h, problem) * MM_PER_M), problem).cpu().numpy()
    fill, where = cfg_pinn["query_fill"], cfg_pinn.get("fill_on", "host")
    if fill == "linear" or where not in ("host", "device"):
        # The linear fill has no closed-form mean of its own, so the part that mean_part took out would be missing.
        raise ValueError(f"[pinn] query_cells needs a smooth query_fill and fill_on = 'host' or 'device', "
                         f"got {fill!r} and {where!r}")
    grid = classical.make_grid(problem, cells)
    to_G = classical.interpolation(grid, G, np.float32, fill, problem)
    # The fill puts the closed-form mean on G itself, so the network gives only its own part here.
    q = query_input(classical.cell_points(grid), {**sp, "mean_part": False, "query_chunk": None})
    on_cpu = sp["bounds"].device.type == "cpu"
    theta = _on_cpu(model, q) if on_cpu and len(model.nets) == 1 else deploy(model, q)

    def rise(h):
        cell_k = rise_k(theta(problems.p_from_h(h, problem) * MM_PER_M), problem)
        if isinstance(cell_k, np.ndarray):
            return to_G(cell_k, h)
        return to_G.on(cell_k.float(), h).cpu().numpy() if where == "device" else to_G(cell_k.cpu().numpy(), h)

    return rise
