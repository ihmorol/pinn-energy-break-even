"""Cell-centred finite differences for the layered chip with Robin faces: grid, reusable parts, solvers, output on G."""

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import LinearOperator, cg, spilu, splu

from pinn_energy_break_even import problems


def make_grid(problem, n_cells):
    """Cell faces and centres in m per axis for n_cells (3,); raises unless every layer interface is a cell face.

    Also gives interfaces, the indices into the z faces of the inner layer interfaces, and k_z (nz,), the conductivity
    of each z cell in W/(m K), which interpolation needs for the value on those faces.
    """
    size, z = problem["size_m"], problem["layer_z_m"]
    counts = n_cells[2] * np.diff(z) / size[2]
    # Layer heights are decimal inputs, so a whole count comes out a few rounding steps off at most.
    if np.any(np.abs(counts - np.rint(counts)) > 16 * np.finfo(float).eps * n_cells[2]):
        raise ValueError(f"problem {problem['workload']}: {n_cells[2]} z cells put a layer interface inside a cell")
    # Faces are built per layer, so each interface is exactly a face and takes the layer above in conductivity().
    z_faces = [np.linspace(lo, hi, int(c) + 1)[:-1] for lo, hi, c in zip(z[:-1], z[1:], np.rint(counts))]
    edges = (*(np.linspace(0, size[a], n_cells[a] + 1) for a in (0, 1)), np.concatenate([*z_faces, z[-1:]]))
    centres = tuple((e[:-1] + e[1:]) / 2 for e in edges)
    return {
        "edges": edges,
        "centres": centres,
        "interfaces": np.cumsum(np.rint(counts).astype(int))[:-1],
        "k_z": problems.conductivity(centres[2], problem),
    }


def assemble_parts(problem, grid):
    """Per-grid parts: A0 (N, N) in W/K, b (N,) in W, and per face (top, bottom) cells, areas in m², r_half in m² K/W."""
    widths = np.meshgrid(*(np.diff(e) for e in grid["edges"]), indexing="ij")
    volume = widths[0] * widths[1] * widths[2]
    # k depends on z only, so the (nz,) array broadcasts over x and y.
    k = problems.conductivity(grid["centres"][2], problem)
    index = np.arange(volume.size).reshape(volume.shape)
    rows, cols, vals = [], [], []
    for axis in range(3):
        r_half, area = widths[axis] / (2 * k), volume / widths[axis]
        lo, hi = (slice(None),) * axis + (slice(None, -1),), (slice(None),) * axis + (slice(1, None),)
        # Series resistance of the two half cells: the harmonic face conductivity across a layer interface.
        g = (area[lo] / (r_half[lo] + r_half[hi])).ravel()
        i, j = index[lo].ravel(), index[hi].ravel()
        rows += [i, j, i, j]
        cols += [j, i, i, j]
        vals += [-g, -g, g, g]
    n = volume.size
    a0 = sparse.coo_array((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)).tocsr()
    robin = [(index[..., c].ravel(), area[..., c].ravel(), r_half[..., c].ravel()) for c in (-1, 0)]
    b = problems.source_cell_power(grid["edges"], problem).ravel()
    return {"A0": a0, "b": b, "robin": robin, "h_box": problem["h_box"]}


def system(parts, h):
    """A0 plus the Robin terms for h = (h_top, h_bot) in W/(m² K): CSR (N, N) in W/K."""
    h = np.asarray(h, dtype=float)
    if h.shape != (2,) or not np.all(np.isfinite(h) & (h > 0)):
        raise ValueError(f"h must be two positive finite values, got {h}")
    d = np.zeros(parts["A0"].shape[0])
    for (cells, area, r_half), h_face in zip(parts["robin"], h, strict=True):
        # The half cell and 1/h in series keep the matrix symmetric positive definite.
        d[cells] += area / (r_half + 1 / h_face)
    return (parts["A0"] + sparse.diags_array(d)).tocsr()


def _amg(A, cfg):
    import pyamg

    build = {"smoothed_aggregation": pyamg.smoothed_aggregation_solver, "ruge_stuben": pyamg.ruge_stuben_solver}
    return build[cfg["amg_kind"]](A).aspreconditioner(cycle=cfg["amg_cycle"])


def _ilu(A, cfg):
    ilu = spilu(A.tocsc(), drop_tol=cfg["ilu_drop_tol"], fill_factor=cfg["ilu_fill_factor"])
    return LinearOperator(A.shape, ilu.solve)


def prepare(parts, method, cfg):
    """Reusable setup from the [classical] table cfg: a function A -> CG preconditioner, or None for "lu"."""
    if method == "lu":
        return None
    if method == "cg_ilu":
        return lambda A: _ilu(A, cfg)
    if method == "cg_amg" and cfg["amg_reuse"] == "per_query":
        return lambda A: _amg(A, cfg)
    if method == "cg_amg" and cfg["amg_reuse"] == "fixed":
        # Valid reuse: CG still solves each query's own matrix to rtol; only the iteration count can change.
        m = _amg(system(parts, parts["h_box"].mean(axis=1)), cfg)
        return lambda A: m
    raise ValueError(f"unknown method {method!r} or amg_reuse {cfg.get('amg_reuse')!r}")


def solve(A, b, method, setup, rtol, maxiter, x0=None):
    """Temperature rise x (N,) in K for A (N, N) in W/K and b (N,) in W, and the CG iteration count (0 for "lu")."""
    if method == "lu":
        x, iters = splu(A.tocsc()).solve(b), 0
    elif method in ("cg_amg", "cg_ilu"):
        iters = 0

        def count(_):
            nonlocal iters
            iters += 1

        # SciPy stops once |b - A x| < max(rtol |b|, atol) with atol = 0, for every CG method and any x0.
        x, info = cg(A, b, x0, rtol=rtol, maxiter=maxiter, M=setup(A), callback=count)
        if info:
            raise RuntimeError(
                f"{method}: CG stopped at its cap of {iters} iterations with residual {np.linalg.norm(b - A @ x):.3e},"
                f" above rtol |b| = {rtol * np.linalg.norm(b):.3e}"
            )
    else:
        raise ValueError(f"unknown method {method!r}")
    if not np.isfinite(x).all():
        raise FloatingPointError(f"{method}: the solution holds NaN or infinity")
    return x, iters


def start(problem, grid, cfg):
    """Function from h to the start (N,) in K of CG: the closed-form mean over x and y if [classical] start = "mean",
    otherwise None (zero). The PINN may use the same closed form ([pinn] mean_part), so both methods get it."""
    if cfg.get("start") is None:
        return lambda h: None
    if cfg["start"] != "mean":
        raise ValueError(f"[classical] start = {cfg['start']!r}, expected 'mean' or no start")
    flux, resistance, drop = problems.lateral_mean(grid["centres"][2], problem)
    columns = len(grid["centres"][0]) * len(grid["centres"][1])
    return lambda h: np.tile(flux(h) * (1 / h[1] + resistance) - drop, columns)


def interpolation(grid, G, dtype=np.float64):
    """Function from cell values x (N,) in K to the rise on the output grid G (M, 3) in m, as (M,) of dtype.

    Linear between cell centres, extrapolated to the faces, constant on a 1-cell axis. The weights do not depend on h,
    so a method builds them once at setup. G is a tensor grid, so a query applies one small matrix per axis.

    In z, each inner layer interface is a node too, with the face value of the scheme: the two half cells in series
    carry the same flux, so T_face = (g_b T_b + g_a T_a) / (g_b + g_a) with g = k / (distance from centre to face).
    Linear interpolation between the two centres would cut across the kink that a conductivity jump puts in the rise,
    an error of first order on the interface; with the face node the rise on G stays second order (#22).
    """
    edges, nodes, faces = grid["edges"], list(grid["centres"]), grid["interfaces"]
    if np.any(G < [e[0] for e in edges]) or np.any(G > [e[-1] for e in edges]):
        raise ValueError("G has points outside the chip")
    axes = [np.unique(column) for column in G.T]
    if not np.array_equal(np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3), G):
        raise ValueError("G is not a tensor grid with z changing fastest")
    z_c, z_f, k = nodes[2], edges[2][faces], grid["k_z"]
    g_below, g_above = k[faces - 1] / (z_f - z_c[faces - 1]), k[faces] / (z_c[faces] - z_f)
    # Maps the cell values of one z column to its nodes: the centres, then the interfaces.
    column, row = np.vstack([np.eye(len(z_c)), np.zeros((len(faces), len(z_c)))]), len(z_c) + np.arange(len(faces))
    column[row, faces - 1] = g_below / (g_below + g_above)
    column[row, faces] = g_above / (g_below + g_above)
    order = np.argsort(np.concatenate([z_c, z_f]), kind="stable")
    nodes[2] = np.concatenate([z_c, z_f])[order]
    weights = []
    for node, x in zip(nodes, axes):
        w = np.ones((len(x), len(node)))
        if len(node) > 1:
            lo, row = np.clip(np.searchsorted(node, x) - 1, 0, len(node) - 2), np.arange(len(x))
            t = (x - node[lo]) / (node[lo + 1] - node[lo])
            w[:] = 0
            w[row, lo], w[row, lo + 1] = 1 - t, t
        weights.append(w)
    weights[2] = weights[2] @ column[order]
    w_x, w_y, w_z = (w.astype(dtype) for w in weights)
    shape = [len(c) for c in grid["centres"]]

    def on_G(x):
        v = w_y @ (x.reshape(shape).astype(dtype, copy=False) @ w_z.T)
        return (w_x @ v.reshape(shape[0], -1)).ravel()

    return on_G


def manufactured(problem, grid, h):
    """Manufactured case for h = (h_top, h_bot): cell powers b (N,) in W and the exact rise (N,) in K at cell centres.

    theta = cos(pi x / Lx) cos(pi y / Ly) Z(z) with Z = a_l + b_l z / Lz + sin(pi z / Lz) in layer l. The a_l and b_l
    keep theta and k dtheta/dz continuous at every interface and meet both Robin conditions; the sides are insulated.
    """
    (lx, ly, lz), k, z_layers = problem["size_m"], problem["k_w_per_mk"], problem["layer_z_m"]
    h_top, h_bot = h
    n_layers, pi = len(k), np.pi
    # Unknowns (a_0, b_0, a_1, b_1, ...); rows: bottom Robin, then value and flux at each interface, then top Robin.
    m, rhs = np.zeros((2 * n_layers, 2 * n_layers)), np.zeros(2 * n_layers)
    m[0, :2], rhs[0] = (-h_bot, k[0] / lz), -k[0] * pi / lz
    for i, s in enumerate(z_layers[1:-1] / lz):
        m[2 * i + 1, 2 * i : 2 * i + 4] = 1, s, -1, -s
        m[2 * i + 2, [2 * i + 1, 2 * i + 3]] = k[i], -k[i + 1]
        rhs[2 * i + 2] = pi * np.cos(pi * s) * (k[i + 1] - k[i])
    m[-1, -2:], rhs[-1] = (h_top, h_top + k[-1] / lz), k[-1] * pi / lz
    a, b = np.linalg.solve(m, rhs).reshape(-1, 2).T
    xf, yf, zf = grid["edges"]
    xc, yc, zc = grid["centres"]
    layer = np.searchsorted(z_layers, zc) - 1

    def z_integral(z):
        # Antiderivative of Z in z, with each cell's own layer coefficients.
        return a[layer] * z + b[layer] * z**2 / (2 * lz) - lz / pi * np.cos(pi * z / lz)

    int_x, int_y = (np.diff(length / pi * np.sin(pi * f / length)) for f, length in ((xf, lx), (yf, ly)))
    int_sin = -lz / pi * np.diff(np.cos(pi * zf / lz))
    # -k laplacian(theta) integrated over each cell.
    int_z = k[layer] * ((pi / lx) ** 2 + (pi / ly) ** 2) * (z_integral(zf[1:]) - z_integral(zf[:-1]))
    int_z += k[layer] * (pi / lz) ** 2 * int_sin
    theta_z = a[layer] + b[layer] * zc / lz + np.sin(pi * zc / lz)
    power = np.einsum("i,j,k->ijk", int_x, int_y, int_z).ravel()
    theta = np.einsum("i,j,k->ijk", np.cos(pi * xc / lx), np.cos(pi * yc / ly), theta_z).ravel()
    return power, theta
