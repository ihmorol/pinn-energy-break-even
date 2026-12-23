"""Break-even analysis: N*, its bootstrap interval and outcome class, the expected setup cost, drift, and the C3 predictor.

Each call works in one unit, J or s, so energy and runtime are never mixed.
"""

import numpy as np
from scipy import optimize, stats

KEYS = ("s_p", "e_p", "s_c", "e_c")


def _finite(*values):
    if not all(np.isfinite(v).all() for v in values):
        raise ValueError("an input holds NaN or infinity")


def _crossing(s_p, e_p, s_c, e_c):
    # inf stands for no crossing, so it sorts above every crossing in the bootstrap distribution.
    gap = np.asarray(e_c - e_p, dtype=float)
    return np.divide(s_p - s_c, gap, out=np.full(gap.shape, np.inf), where=gap > 0)


def n_star(s_p, e_p, s_c, e_c):
    """N* = (s_p - s_c) / (e_c - e_p) from setup costs s and per-query costs e in J or s; None when e_c <= e_p."""
    _finite(s_p, e_p, s_c, e_c)
    n = _crossing(s_p, e_p, s_c, e_c)
    return None if np.isinf(n) else float(n)


def expected_setup(t_tune, t_attempt, p_pass):
    """Expected PINN setup cost S_P = t_tune + t_attempt / p_pass in J or s; t_attempt may be one value or (k,)."""
    _finite(t_tune, t_attempt, p_pass)
    if not 0 < p_pass <= 1:
        raise ValueError(f"p_pass must satisfy 0 < p_pass <= 1, got {p_pass}")
    return t_tune + t_attempt / p_pass


def interval(samples, n_resamples, confidence, seed):
    """Percentile bootstrap interval of N* in J or s, with the share of resamples that have no crossing.

    samples holds independent s_p (k,) per training attempt, e_p (r,) and e_c (r,) per query block, and s_c (r_c,).
    Returns lo and hi, each None when it falls among the resamples with no crossing, and frac_none.
    """
    data = [np.asarray(samples[key], dtype=float) for key in KEYS]
    _finite(*data)
    # A percentile at or next to the infinite no-crossing values comes out as inf or NaN.
    with np.errstate(invalid="ignore"):
        res = stats.bootstrap(
            data,
            lambda *x, axis: _crossing(*(a.mean(axis) for a in x)),
            n_resamples=n_resamples,
            confidence_level=confidence,
            method="percentile",
            paired=False,
            vectorized=True,
            rng=seed,
        )
    lo, hi = (float(v) if np.isfinite(v) else None for v in res.confidence_interval)
    return {"lo": lo, "hi": hi, "frac_none": float(np.isinf(res.bootstrap_distribution).mean())}


def outcome(n_point, lo, hi, frac_none, n_measured_max, confidence, reverse=None):
    """Outcome class of methodology Sec. 1 from the point N*, its interval lo..hi and the no-crossing share frac_none.

    reverse is the query count after which the classical solver is cheaper, when the PINN is cheaper before it.
    """
    if n_point is None:
        # A finite lower end means more than a tail of resamples cross, so a crossing is not ruled out.
        if lo is not None:
            return "indistinguishable"
        return "no_crossing" if reverse is None else "cheaper_at_first"
    if frac_none > (1 - confidence) / 2 or hi is None:
        return "indistinguishable"
    if hi <= 0:
        return "cheaper_from_start"
    return "crossing_measured" if hi <= n_measured_max else "crossing_extrapolated"


def drift(per_query, position):
    """Least-squares slope of per-query cost (k,) in J or s against block position (k,), over the mean cost."""
    _finite(per_query, position)
    return float(stats.linregress(position, per_query).slope / np.mean(per_query))


def _power_floor(cost, a, b, floor):
    return a * cost**-b + floor


def predict_n_star(pilot, cfg):
    """C3 predicted N* per target in J or s, from error = a * cost**-b + floor fitted to the pilot training curve.

    pilot holds cost (n,) and error (n,) at the pilot checkpoints, t_tune, p_pass, e_p, and targets, s_c, e_c (m,).
    cfg is the [analysis] table. A target is unreachable when it is at or below the floor or when b <= 0. A fit that
    does not converge is a result too: fit_failed holds the reason and no target gets a prediction.
    """
    if cfg["predictor_model"] != "power_law_floor":
        raise ValueError(f"unknown predictor_model {cfg['predictor_model']!r}")
    cost, error = np.asarray(pilot["cost"], dtype=float), np.asarray(pilot["error"], dtype=float)
    _finite(cost, error)
    # The straight line in log-log gives the start; the fit is in log error because errors span decades.
    slope, intercept = np.polyfit(np.log(cost), np.log(error), 1)
    try:
        popt, _ = optimize.curve_fit(
            lambda c, *p: np.log(_power_floor(c, *p)),
            cost,
            np.log(error),
            p0=(np.exp(intercept), -slope, 0.0),
            bounds=([0.0, -np.inf, 0.0], np.inf),
        )
    except RuntimeError as failure:
        # curve_fit raises RuntimeError when it does not converge.
        rows = [{"target": target, "unreachable": None} for target in pilot["targets"]]
        return {"a": None, "b": None, "floor": None, "fit_failed": str(failure), "targets": rows}
    a, b, floor = map(float, popt)
    rows = []
    for target, s_c, e_c in zip(pilot["targets"], pilot["s_c"], pilot["e_c"], strict=True):
        row = {"target": target, "unreachable": b <= 0 or target <= floor}
        if not row["unreachable"]:
            row["t_attempt"] = (a / (target - floor)) ** (1 / b)
            row["s_p"] = expected_setup(pilot["t_tune"], row["t_attempt"], pilot["p_pass"])
            row["n_star"] = n_star(row["s_p"], pilot["e_p"], s_c, e_c)
        rows.append(row)
    return {"a": a, "b": b, "floor": floor, "fit_failed": None, "targets": rows}
