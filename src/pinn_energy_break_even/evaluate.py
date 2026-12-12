"""The one error check that the classical solver, the PINN and the warm start all use."""

import numpy as np


def rel_l2(rise, ref):
    """Relative L2 error of a temperature rise (M,) in K against the reference rise (M,) in K."""
    rise, ref = np.asarray(rise, dtype=float), np.asarray(ref, dtype=float)
    if rise.shape != ref.shape:
        raise ValueError(f"rise has shape {rise.shape}, reference has shape {ref.shape}")
    if not (np.isfinite(rise).all() and np.isfinite(ref).all()):
        raise ValueError("rise or reference holds NaN or infinity")
    norm = np.linalg.norm(ref)
    if norm == 0:
        raise ValueError("reference has zero norm")
    return float(np.linalg.norm(rise - ref) / norm)


def errors(predict, params, refs):
    """Relative L2 error per parameter row, shape (n,); predict maps one row of params (n, 2) to the rise on G (M,)."""
    return np.array([rel_l2(predict(p), ref) for p, ref in zip(params, refs, strict=True)])


QUANTILE_METHODS = ("linear", "lower")


def passes(errors, target, rule, quantile=None, method="linear"):
    """True when the worst error, or the given quantile of the errors, is at or below the target.

    method is the numpy quantile method: "linear" (numpy's default) or "lower", the sorted error at
    floor(quantile * (n - 1)). With quantile 0.95, "lower" is the second-largest of 12 or 20 errors, so at most one
    of them may miss the target.
    """
    if rule == "worst":
        summary = np.max(errors)
    elif rule == "quantile":
        if method not in QUANTILE_METHODS:
            raise ValueError(f"unknown quantile method {method!r}, expected one of {QUANTILE_METHODS}")
        summary = np.quantile(errors, quantile, method=method)
    else:
        raise ValueError(f"unknown rule {rule!r}, expected 'worst' or 'quantile'")
    return bool(summary <= target)


def rule_label(rule, quantile=None, method="linear"):
    """The acceptance rule as a run record states it: "worst", "quantile 0.9" or "quantile 0.95, lower"."""
    if rule == "worst":
        return "worst"
    return f"quantile {quantile}" if method == "linear" else f"quantile {quantile}, {method}"
