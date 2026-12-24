"""Break-even analysis: N*, its bootstrap interval and outcome class, the expected setup cost, drift, and the C3 predictor.

Each call works in one unit, J or s, so energy and runtime are never mixed.
"""

import numpy as np
from scipy import stats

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


def attempt_cost(unit_cost, train):
    """Predicted cost in J or s of one training attempt with a fixed budget, from the cost of its counted parts.

    unit_cost holds start (one-time cost and first step), adam (one step), lbfgs (one iteration) and check (one
    validation pass). train is the [train] table. The checks are those of pinn.train plus the final one of the script.
    """
    _finite(*unit_cost.values())
    adam, lbfgs, every = train["adam_steps"], train["lbfgs_max_iter"], train["val_every"]
    checks = -(-adam // every) + 1 + -(-lbfgs // every) + 1
    return unit_cost["start"] + adam * unit_cost["adam"] + lbfgs * unit_cost["lbfgs"] + checks * unit_cost["check"]


def predict(t_tune, t_attempt, p_pass, e_p, s_c, e_c, margin, planned_queries):
    """C3 prediction in J or s for one recipe and target, made before the training.

    p_pass lists the pass rates to assume, the headline first; each gives one N*. The outcome is no_crossing when a PINN
    query costs more than a classical one, too_close when the two differ by less than margin of e_c, and crossing
    otherwise. free_queries is the lower bound of N* at the headline pass rate: a PINN whose queries cost nothing.
    worth_training says whether the headline N* is within planned_queries.
    """
    gap = (e_c - e_p) / e_c
    outcome = "too_close" if abs(gap) < margin else "crossing" if gap > 0 else "no_crossing"
    s_p = [expected_setup(t_tune, t_attempt, p) for p in p_pass]
    found = [n_star(s, e_p, s_c, e_c) if outcome == "crossing" else None for s in s_p]
    return {
        "t_tune": t_tune, "t_attempt": t_attempt, "p_pass": p_pass, "s_p": s_p, "e_p": e_p, "s_c": s_c, "e_c": e_c,
        "outcome": outcome, "n_star": found, "free_queries": n_star(s_p[0], 0.0, s_c, e_c),
        "worth_training": found[0] is not None and found[0] <= planned_queries,
    }


def check_prediction(predicted, measured, factor):
    """How a prediction compares with the measured cell of the same recipe, target, device and unit.

    parts gives predicted over measured for each input, S_P at the measured pass rate, so a miss can be traced. correct
    needs the same answer to "is there a crossing?", and N* within the factor when there is one. It is None when either
    side could not decide. ratio reads the headline pass rate of the prediction. ratio_at_pass_rate uses the pass rate
    that was measured, which no prediction can know, so it shows how good the costs alone were.
    """
    s_p = expected_setup(predicted["t_tune"], predicted["t_attempt"], measured["p_pass"])
    parts = {"s_p": s_p / measured["s_p"]}
    parts |= {k: predicted[k] / measured[k] for k in ("e_p", "s_c", "e_c") if measured[k]}
    says = {"crossing": True, "no_crossing": False}.get(predicted["outcome"])
    found = {"crossing_measured": True, "crossing_extrapolated": True, "no_crossing": False,
             "cheaper_at_first": False}.get(measured.get("outcome"))
    ratio = predicted["n_star"][0] / measured["n_star"] if says and found else None
    known = n_star(s_p, *(predicted[k] for k in ("e_p", "s_c", "e_c"))) / measured["n_star"] if says and found else None
    correct = None if None in (says, found) else says == found and (ratio is None or 1 / factor <= ratio <= factor)
    return {"predicted_outcome": predicted["outcome"], "predicted_n_star": predicted["n_star"], "ratio": ratio,
            "ratio_at_pass_rate": known, "correct": correct, "parts": parts}
