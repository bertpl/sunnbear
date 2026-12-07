"""This module computes the points of Roberts' R_d sequence, a low-discrepancy sequence in `d` dimensions.

The sequence generalizes the additive recurrence of the golden ratio to `d` dimensions, and its points cover the unit
cube more evenly than random points do.

References:
    Roberts, M. (2018). *The Unreasonable Effectiveness of Quasirandom Sequences*.
    https://extremelearning.com.au/unreasonable-effectiveness-of-quasirandom-sequences/
"""

import functools
import math

import numpy as np


# ==================================================================================================
#  R_d points
# ==================================================================================================
def compute_r_d_points(*, n_points: int, n_dims: int) -> np.ndarray:
    """Return the points 1 to `n_points` of Roberts' R_d sequence in `n_dims` dimensions, 1 row per point.

    The k-th point is `frac(0.5 + k*alpha_j)` on axis `j`, with `alpha_j = phi_d^-(j+1)` and phi_d the generalized
    golden ratio of `d = n_dims` (`compute_generalized_golden_ratio`).
    """
    phi = compute_generalized_golden_ratio(n_dims=n_dims)
    alphas = np.empty(n_dims)
    alphas[0] = 1.0 / phi
    for j in range(1, n_dims):
        alphas[j] = alphas[j - 1] / phi
    ks = np.arange(1, n_points + 1, dtype=np.float64)
    return (0.5 + ks[:, None] * alphas[None, :]) % 1.0


# ==================================================================================================
#  Generalized golden ratio
# ==================================================================================================
@functools.cache
def compute_generalized_golden_ratio(*, n_dims: int) -> float:
    """Return phi_d, the root above 1 of `x^(d+1) = x + 1` for `d = n_dims`, on which Roberts' R_d sequence is built.

    phi_1 is the golden ratio, and phi_2 the plastic number. Bisection between 1 and 2 finds the root to float64
    precision; bisection evaluates the power by repeated multiplication, not `**`, whose rounding may differ between
    platforms, so the root is the same on every platform.
    """

    def residual(x: float) -> float:
        return math.prod([x] * (n_dims + 1)) - x - 1.0

    # the residual is -1 at x = 1 and at least 1 at x = 2, and it increases between them, so the root lies between;
    # bisection stops once no float64 lies strictly between lo and hi, and whichever of lo and hi has the smaller
    # residual is returned
    lo, hi = 1.0, 2.0
    mid = (lo + hi) / 2
    while mid not in (lo, hi):
        if residual(mid) < 0.0:
            lo = mid
        else:
            hi = mid
        mid = (lo + hi) / 2
    if abs(residual(lo)) <= abs(residual(hi)):
        return lo
    else:
        return hi
