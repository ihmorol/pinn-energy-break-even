"""Cell-centred finite differences for the layered chip with Robin faces: grid, reusable parts, solvers, output on G."""

import numpy as np
from scipy import sparse
from scipy.interpolate import CubicSpline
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
    """Per-grid parts: A0 (N, N) in W/K, b (N,) in W, and per face (top, bottom) cells, areas in m², r_half in m² K/W.

    diagonal holds the place of each row's diagonal entry in A0.data, so that system can add to it directly.
    """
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
    diagonal = np.flatnonzero(a0.indices == np.repeat(np.arange(n), np.diff(a0.indptr)))
    robin = [(index[..., c].ravel(), area[..., c].ravel(), r_half[..., c].ravel()) for c in (-1, 0)]
    b = problems.source_cell_power(grid["edges"], problem).ravel()
    return {"A0": a0, "diagonal": diagonal, "b": b, "robin": robin, "h_box": problem["h_box"]}


def system(parts, h):
    """A0 plus the Robin terms for h = (h_top, h_bot) in W/(m² K): CSR (N, N) in W/K."""
    h = np.asarray(h, dtype=float)
    if h.shape != (2,) or not np.all(np.isfinite(h) & (h > 0)):
        raise ValueError(f"h must be two positive finite values, got {h}")
    a0 = parts["A0"]
    # Only the diagonal depends on h, so a query copies the values and keeps the sparsity pattern (valid reuse).
    data = a0.data.copy()
    for (cells, area, r_half), h_face in zip(parts["robin"], h, strict=True):
        # The half cell and 1/h in series keep the matrix symmetric positive definite.
        data[parts["diagonal"][cells]] += area / (r_half + 1 / h_face)
    return sparse.csr_array((data, a0.indices, a0.indptr), shape=a0.shape)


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
    if method == "cg_lu":
        # Valid reuse, as for "fixed" below: one factorization at the centre of the h box preconditions every query.
        lu = splu(system(parts, parts["h_box"].mean(axis=1)).tocsc())
        m = LinearOperator(parts["A0"].shape, lu.solve)
        return lambda A: m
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
    elif method in ("cg_amg", "cg_ilu", "cg_lu"):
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


def start(problem, grid, cfg, parts=None):
    """Function from h to the start (N,) in K of CG, from [classical] start; without it CG starts from zero.

    "mean": the closed-form mean over x and y. The PINN may use the same closed form ([pinn] mean_part), so both methods
    get it. "stored": that mean, plus how one solution at the centre of the h box differs from its own mean. The setup
    solves that one system from parts; every query still checks the residual of its own system against rtol, and CG
    takes no iteration when the start meets it already.
    """
    if cfg.get("start") is None:
        return lambda h: None
    if cfg["start"] not in ("mean", "stored"):
        raise ValueError(f"[classical] start = {cfg['start']!r}, expected 'mean', 'stored' or no start")
    flux, resistance, drop = problems.lateral_mean(grid["centres"][2], problem)
    columns = len(grid["centres"][0]) * len(grid["centres"][1])

    def mean(h):
        return np.tile(flux(h) * (1 / h[1] + resistance) - drop, columns)

    if cfg["start"] == "mean":
        return mean
    centre = parts["h_box"].mean(axis=1)
    rest = splu(system(parts, centre).tocsc()).solve(parts["b"]) - mean(centre)
    return lambda h: mean(h) + rest


def _cosines(n):
    """Orthonormal cosine modes of n equal cells with insulated ends, shape (modes, cells)."""
    modes = np.cos(np.pi * np.outer(np.arange(n), np.arange(n) + 0.5) / n) * np.sqrt(2 / n)
    modes[0] /= np.sqrt(2)
    return modes


def transform(problem, grid):
    """Direct solver for this kind of chip: a function from h (2,) in W/(m² K) to the rise x (N,) in K.

    The sides are insulated and each layer is even, so cosines in x and y split the scheme's matrix into one small
    tridiagonal system in z per mode. h changes two entries of each, a rank-2 change, so the setup solves three
    right-hand sides per mode and a query only combines them. It gives the solution of system(parts, h) up to rounding,
    without a matrix, a tolerance or an iteration. It does not work for other shapes or for layers that vary in x or y.
    """
    nx, ny, nz = (len(c) for c in grid["centres"])
    (lx, ly, _), dz, k = problem["size_m"], np.diff(grid["edges"][2]), grid["k_z"]
    dx, dy, r_half = lx / nx, ly / ny, dz / (2 * k)
    area = dx * dy
    cos_x, cos_y = _cosines(nx), _cosines(ny)
    lam_x, lam_y = (2 - 2 * np.cos(np.pi * np.arange(n) / n) for n in (nx, ny))

    def faces(h):
        """Conductance in W/K from the bottom and the top cell to ambient, as in system."""
        return area / (r_half[0] + 1 / h[1]), area / (r_half[-1] + 1 / h[0])

    centre = faces(problem["h_box"].mean(axis=1))
    g = area / (r_half[:-1] + r_half[1:])
    diagonal = (lam_x[:, None] * dy / dx + lam_y * dx / dy)[..., None] * (k * dz) + np.r_[g, 0] + np.r_[0, g]
    diagonal[..., 0] += centre[0]
    diagonal[..., -1] += centre[1]
    # Right-hand sides per mode: the power, and a unit of heat into the bottom and into the top cell.
    x = np.zeros((nx, ny, nz, 3))
    power = problems.source_cell_power(grid["edges"], problem)
    x[..., 0] = (cos_x @ (cos_y @ power).reshape(nx, -1)).reshape(nx, ny, nz)
    x[..., 0, 1] = x[..., -1, 2] = 1
    for i in range(1, nz):
        ratio = g[i - 1] / diagonal[..., i - 1]
        diagonal[..., i] -= g[i - 1] * ratio
        x[..., i, :] += ratio[..., None] * x[..., i - 1, :]
    x[..., -1, :] /= diagonal[..., -1, None]
    for i in range(nz - 2, -1, -1):
        x[..., i, :] = (x[..., i, :] + g[i] * x[..., i + 1, :]) / diagonal[..., i, None]
    at_centre, from_bottom, from_top = (x[..., j].copy() for j in range(3))
    ends = [[v[..., 0], v[..., -1]] for v in (at_centre, from_bottom, from_top)]

    def solve_h(h):
        d_bottom, d_top = (new - old for new, old in zip(faces(h), centre))
        # Rise of the two outer cells per mode, from their 2 x 2 system; the change of h acts through them only.
        a, b, c, d = 1 + ends[1][0] * d_bottom, ends[2][0] * d_top, ends[1][1] * d_bottom, 1 + ends[2][1] * d_top
        det = a * d - b * c
        bottom, top = (d * ends[0][0] - b * ends[0][1]) / det, (a * ends[0][1] - c * ends[0][0]) / det
        modes = at_centre - (d_bottom * bottom)[..., None] * from_bottom - (d_top * top)[..., None] * from_top
        return (cos_x.T @ (cos_y.T @ modes).reshape(nx, -1)).ravel()

    return solve_h


def solver(problem, grid, cfg, timed=lambda name, f, *args: f(*args)):
    """A query of the [classical] setting cfg on this grid: f(h, x0=None) -> (rise x (N,) in K, CG iterations).

    What does not depend on h is built in this call, so it is setup cost. x0 replaces the setting's own start of CG.
    timed(name, f, *args) runs each phase, so that a sweep can add up their times.

    [classical] rebuild = true keeps nothing between queries: each one builds its own matrix and preconditioner, as a
    solver does when it is called afresh for every design.
    """
    if cfg.get("rebuild"):
        afresh = {**cfg, "rebuild": False}
        return lambda h, x0=None: solver(problem, grid, afresh, timed)(h, x0)
    if cfg["method"] == "transform":
        direct = timed("setup", transform, problem, grid)
        return lambda h, x0=None: (timed("solve", direct, h), 0)
    parts = timed("assembly", assemble_parts, problem, grid)
    setup = timed("setup", prepare, parts, cfg["method"], cfg)
    first = start(problem, grid, cfg, parts)

    def query(h, x0=None):
        A = timed("system", system, parts, h)
        # LU uses neither rtol nor maxiter, so an LU setting may leave both out; the record then shows null.
        return timed("solve", solve, A, parts["b"], cfg["method"], setup, cfg.get("rtol"), cfg.get("maxiter"),
                     first(h) if x0 is None else x0)

    return query


FILLS = ("linear", "smooth", "smooth_z")


def cell_points(grid):
    """Cell centres (N, 3) in m, in the order of the solver's unknowns."""
    return np.stack(np.meshgrid(*grid["centres"], indexing="ij"), axis=-1).reshape(-1, 3)


def _linear(nodes, x):
    """Weights (len(x), len(nodes)) of linear interpolation, extrapolated at the ends, constant for one node."""
    w = np.ones((len(x), len(nodes)))
    if len(nodes) > 1:
        lo, row = np.clip(np.searchsorted(nodes, x) - 1, 0, len(nodes) - 2), np.arange(len(x))
        t = (x - nodes[lo]) / (nodes[lo + 1] - nodes[lo])
        w[:] = 0
        w[row, lo], w[row, lo + 1] = 1 - t, t
    return w


def _mirrored_cubic(centres, length, x):
    """Weights of a cubic spline through the cell centres and their mirror images at both insulated sides.

    The mirror images give the spline the zero slope that the rise has at the sides.
    """
    if len(centres) == 1:
        return np.ones((len(x), 1))
    unit = np.eye(len(centres))
    nodes = np.concatenate([-centres[::-1], centres, 2 * length - centres[::-1]])
    return CubicSpline(nodes, np.vstack([unit[::-1], unit, unit[::-1]]))(x)


def interpolation(grid, G, dtype=np.float64, fill="linear", problem=None):
    """Function on_G(x, h) from cell values x (N,) in K to the rise on the output grid G (M, 3) in m, as (M,) of dtype.

    Linear between cell centres, extrapolated to the faces, constant on a 1-cell axis. The weights do not depend on h,
    so a method builds them once at setup. G is a tensor grid, so a query applies one small matrix per axis.

    In z, each inner layer interface is a node too, with the face value of the scheme: the two half cells in series
    carry the same flux, so T_face = (g_b T_b + g_a T_a) / (g_b + g_a) with g = k / (distance from centre to face).
    Linear interpolation between the two centres would cut across the kink that a conductivity jump puts in the rise,
    an error of first order on the interface; with the face node the rise on G stays second order (#22).

    fill = "smooth" costs a query the same and is more accurate: cubic splines in x and y, and the mean of the rise over
    x and y comes from its closed form (problems.lateral_mean) at every height of G, so only the rest is interpolated.
    "smooth_z" also uses a cubic in z inside each layer. Both need the problem, and h in every call. The classical
    solver and the PINN share this function, so neither gets a better fill than the other.
    """
    if fill not in FILLS:
        raise ValueError(f"unknown fill {fill!r}, expected one of {FILLS}")
    edges, centres, faces = grid["edges"], grid["centres"], grid["interfaces"]
    if np.any(G < [e[0] for e in edges]) or np.any(G > [e[-1] for e in edges]):
        raise ValueError("G has points outside the chip")
    axes = [np.unique(column) for column in G.T]
    if not np.array_equal(np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3), G):
        raise ValueError("G is not a tensor grid with z changing fastest")
    z_c, z_f, k = centres[2], edges[2][faces], grid["k_z"]
    g_below, g_above = k[faces - 1] / (z_f - z_c[faces - 1]), k[faces] / (z_c[faces] - z_f)
    # Maps the cell values of one z column to its nodes: the centres, then the interfaces.
    column, row = np.vstack([np.eye(len(z_c)), np.zeros((len(faces), len(z_c)))]), len(z_c) + np.arange(len(faces))
    column[row, faces - 1] = g_below / (g_below + g_above)
    column[row, faces] = g_above / (g_below + g_above)
    order = np.argsort(np.concatenate([z_c, z_f]), kind="stable")
    z, column = np.concatenate([z_c, z_f])[order], column[order]
    if fill == "linear":
        w_x, w_y = (_linear(c, x) for c, x in zip(centres[:2], axes))
    else:
        w_x, w_y = (_mirrored_cubic(c, e[-1], x) for c, e, x in zip(centres[:2], edges, axes))
    w_z = _linear(z, axes[2]) @ column
    if fill == "smooth_z":
        cuts = [edges[2][0], *z_f, edges[2][-1]]
        for lo, hi in zip(cuts[:-1], cuts[1:]):
            own, at = (z >= lo) & (z <= hi), (axes[2] >= lo) & (axes[2] <= hi)
            if own.sum() > 2:
                w_z[at] = CubicSpline(z[own], column[own])(axes[2][at])
    w_x, w_y, w_z = (w.astype(dtype) for w in (w_x, w_y, w_z))
    shape = [len(c) for c in centres]
    if fill != "linear":
        flux, resistance, drop = problems.lateral_mean(axes[2], problem)

    def apply(x, h, w_x, w_y, w_z_t, convert):
        columns = x.reshape(shape) @ w_z_t
        if fill != "linear":
            # The rows of w_x and w_y sum to 1, so a change of the mean here is the same change on all of G.
            mean = convert((flux(h) * (1 / h[1] + resistance) - drop).astype(dtype))
            columns = columns + (mean - columns.mean((0, 1)))
        return (w_x @ (w_y @ columns).reshape(shape[0], -1)).ravel()

    def on_G(x, h=None):
        return apply(x.astype(dtype, copy=False), h, w_x, w_y, w_z.T, lambda a: a)

    on_device = {}

    def on(x, h=None):
        """The same fill for a torch tensor x, on its device and with its answer there."""
        if x.device not in on_device:
            on_device[x.device] = [x.new_tensor(w) for w in (w_x, w_y, w_z.T)]
        return apply(x, h, *on_device[x.device], x.new_tensor)

    on_G.on = on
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
