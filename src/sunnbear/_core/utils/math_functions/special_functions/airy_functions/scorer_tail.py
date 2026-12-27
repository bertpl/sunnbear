"""This module computes the Scorer functions where they fall like ``1/x``, from their asymptotic series in ``1/x^3``.

``T(x) = 1/(pi*x)*(1 + 2/x^3 + 40/x^6 + ...)`` is ``Gi(x)`` on the positive side and ``-Hi(x)`` on the negative side
(DLMF 9.12.25 and 9.12.27). The ``k``-th term is the one before it times ``(3*k - 2)*(3*k - 1)/x^3``. The series
diverges, so it is summed up to its smallest term, which for ``|x| >= 14.5`` is below 2e-16 times the sum.
"""

import math

import numba

# `scorer_functions_and_derivatives_by_maclaurin_series` is accurate up to this |x|, and the series of this module is
# accurate from this |x| on.
SCORER_TAIL_MIN_ABS_X = 14.5
# `gi_or_minus_hi_tail_difference` applies only below this |offset|/|r|. Beyond it, T(r + offset) and T(r) differ by
# about 10% or more, so subtracting them costs at most about 1 digit.
_MAX_RELATIVE_OFFSET = 0.1
_TOLERANCE = 2.0**-60


@numba.njit
def gi_or_minus_hi_tail_and_derivative(x: float) -> tuple[float, float]:
    """Return ``T(x)`` and ``T'(x)`` for ``|x| >= 14.5``.

    ``T`` is ``Gi`` for ``x > 0`` and ``-Hi`` for ``x < 0``.
    """
    x_cubed = x * x * x
    term = 1.0 / (math.pi * x)
    total = term
    minus_x_times_derivative = term
    k = 1
    ratio = 2.0 / x_cubed
    while abs(ratio) < 1.0 and abs(term) > _TOLERANCE * abs(total):
        term *= ratio
        total += term
        minus_x_times_derivative += (3.0 * k + 1.0) * term
        k += 1
        ratio = (3.0 * k - 2.0) * (3.0 * k - 1.0) / x_cubed
    return total, -minus_x_times_derivative / x


@numba.njit
def is_within_gi_or_minus_hi_tail_difference_range(offset: float, r: float) -> bool:
    """Return whether `gi_or_minus_hi_tail_difference` applies; False where ``r`` or ``offset`` is NaN."""
    return abs(r) > SCORER_TAIL_MIN_ABS_X and abs(offset) < _MAX_RELATIVE_OFFSET * abs(r)


@numba.njit
def gi_or_minus_hi_tail_difference(offset: float, r: float) -> float:
    """Return ``T(r + offset) - T(r)``, where `is_within_gi_or_minus_hi_tail_difference_range` holds.

    ``T`` is ``Gi`` for ``r > 0`` and ``-Hi`` for ``r < 0``.

    The differences of the terms ``x^-(3*k + 1)`` are summed, each through `math.expm1`, so that none of them cancels.
    """
    log_ratio = math.log1p(offset / r)
    r_cubed = r * r * r
    term_at_r = 1.0 / (math.pi * r)
    difference = term_at_r * math.expm1(-log_ratio)
    last_change = difference
    k = 1
    ratio = 2.0 / r_cubed
    while abs(ratio) < 1.0 and abs(last_change) > _TOLERANCE * abs(difference):
        term_at_r *= ratio
        last_change = term_at_r * math.expm1(-(3.0 * k + 1.0) * log_ratio)
        difference += last_change
        k += 1
        ratio = (3.0 * k - 2.0) * (3.0 * k - 1.0) / r_cubed
    return difference
