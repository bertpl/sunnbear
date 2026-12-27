"""This module holds the difference of 2 values of the Hurwitz zeta function, ``zeta(x, q) - zeta(r, q)``.

For ``x > 1`` and ``q > 0``, ``zeta(x, q)`` is the sum of the terms ``(q + k)^-x`` over ``k = 0, 1, 2, ...`` (DLMF
25.11.1). It continues analytically to every other real ``x``, except to its pole at 1. At ``q = 1``, it is the Riemann
zeta function.

`hurwitz_zeta_difference` computes both values with the Euler-Maclaurin sum of ``zeta``. It adds the first
`_N_SUMMED_TERMS` terms, and expands the rest of the sum at ``w = q + _N_SUMMED_TERMS`` (DLMF 25.11.4 and 25.11.28),
with 1 Bernoulli term for each ``j`` from 1 to the length of `BERNOULLI_TERM_FACTORS`:

    w^(1 - x)/(x - 1) + w^-x/2 + sum over j of B_2j/(2j)!*(x)_(2j - 1)*w^(1 - x - 2j)

Here, ``B_2j`` is a Bernoulli number, and ``(x)_m = x*(x + 1)*...*(x + m - 1)``.

Each term of ``zeta(r, q)`` is subtracted from the same term of ``zeta(x, q)``. Next to ``offset = x - r = 0``, the
difference of the 2 terms is computed in a form proportional to ``offset``, so that the difference of the 2 values keeps
its relative accuracy there.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/25.11).
"""

import math

import numba

from .gamma.bernoulli_numbers import BERNOULLI_NUMBERS_B2_B4_TO_B30
from .reciprocal_power_difference import reciprocal_power_difference

# These are the factors B_2j/(2j)! of the Bernoulli terms, for j from 1 on.
#
# With `_N_SUMMED_TERMS` terms (q + k)^-x and these Bernoulli terms, the Euler-Maclaurin sum leaves a remainder whose
# absolute value is below 1e-21 for x from -2 to 1, and whose value relative to zeta(x, q) is below 1e-21 for x above 1.
BERNOULLI_TERM_FACTORS = tuple(
    float(b / math.factorial(2 * j)) for j, b in enumerate(BERNOULLI_NUMBERS_B2_B4_TO_B30[:12], start=1)
)
_N_SUMMED_TERMS = 10

# exp(709) lies just below the largest float64.
_HIGHEST_EXPONENT = 709.0


@numba.njit
def hurwitz_zeta_difference(x_minus_1: float, offset: float, r_minus_1: float, q: float) -> float:
    """Return ``zeta(x, q) - zeta(r, q)`` for ``offset = x - r``, without cancellation next to ``offset = 0``.

    ``x`` and ``r`` lie at -2 or above, and ``q`` is above 0.

    The function takes both ``x_minus_1`` and ``offset``, because computing 1 of them from the other can lose precision:
    ``x - r`` loses it next to ``offset = 0``, and ``r_minus_1 + offset`` loses it where ``x`` lies much closer to the
    pole at 1 than ``r``.

    For ``x`` and ``r`` at 0 or above, the relative error of the difference is:

    - about 1e-15 next to ``offset = 0``;
    - elsewhere, at most about the larger of 1e-15 and ``2e-16*|ln(q)|*max(x, r)``, because the power ``q^-x`` magnifies
      the rounding of ``r_minus_1 + offset``.

    The relative error is larger where the terms of the sum cancel: for ``x`` and ``r`` next to an extremum of ``zeta``
    or on both sides of it, and below 0, where it grows to about 1e-11 at -2.

    The result is infinite where ``x`` or ``r`` is the pole, and where ``zeta(x, q)`` or ``zeta(r, q)`` overflows
    float64. It is NaN where ``q`` is not above 0, or an argument is infinite or NaN.
    """
    if not (0.0 < q < math.inf and math.isfinite(x_minus_1) and math.isfinite(offset) and math.isfinite(r_minus_1)):
        return math.nan
    elif x_minus_1 == 0.0:
        return math.inf
    elif r_minus_1 == 0.0:
        return -math.inf
    elif -math.log(q) * (1.0 + max(x_minus_1, r_minus_1)) > _HIGHEST_EXPONENT:
        # q^-x or q^-r overflows; the larger of x and r gives the larger power
        return math.copysign(math.inf, offset)
    else:
        return _difference_by_euler_maclaurin(x_minus_1, offset, r_minus_1, q)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _difference_by_euler_maclaurin(x_minus_1: float, offset: float, r_minus_1: float, q: float) -> float:
    """Return ``zeta(x, q) - zeta(r, q)`` from the Euler-Maclaurin sum, for finite arguments away from the pole.

    Each power ``base^-x`` is computed as ``base^-(x - 1)/base``, because ``x = 1 + x_minus_1`` rounds where ``x`` lies
    next to the pole.

    The terms of the expansion at ``w`` are subtracted in a form proportional to ``offset`` where ``w^-offset`` is close
    to 1. Elsewhere, the 2 values are subtracted as they are, because they differ by enough that the subtraction loses
    little precision, while the terms of the form proportional to ``offset`` would cancel.
    """
    x = 1.0 + x_minus_1
    r = 1.0 + r_minus_1

    # --- the terms (q + k)^-x - (q + k)^-r ------
    total = 0.0
    for k in range(_N_SUMMED_TERMS - 1, -1, -1):
        base = q + k
        total += reciprocal_power_difference(base, offset, r_minus_1) / base

    # --- the first 2 terms of the expansion -----
    w = q + _N_SUMMED_TERMS
    reciprocal_power_at_x_minus_1 = math.pow(w, -x_minus_1)
    reciprocal_power_at_r_minus_1 = math.pow(w, -r_minus_1)
    difference_of_reciprocal_powers = reciprocal_power_difference(w, offset, r_minus_1)
    is_power_ratio_near_1 = abs(offset * math.log(w)) < 0.5
    # with p(s) = w^(1 - s), the 1st term is p(x)/(x - 1) - p(r)/(r - 1) = (p(x) - p(r) - offset/(r - 1)*p(r))/(x - 1)
    if is_power_ratio_near_1:
        total += (difference_of_reciprocal_powers - offset / r_minus_1 * reciprocal_power_at_r_minus_1) / x_minus_1
    else:
        total += reciprocal_power_at_x_minus_1 / x_minus_1 - reciprocal_power_at_r_minus_1 / r_minus_1
    total += 0.5 * difference_of_reciprocal_powers / w

    # --- the Bernoulli terms --------------------
    # `term_at_x` is (x)_m*w^(-x - m), and `term_at_r` is the same with r; `term_difference` is their difference.
    # Dividing by w at each step of m keeps the 3 values from overflowing for a large x or r.
    term_at_x = x * reciprocal_power_at_x_minus_1 / (w * w)
    term_at_r = r * reciprocal_power_at_r_minus_1 / (w * w)
    term_difference = (x * difference_of_reciprocal_powers + offset * reciprocal_power_at_r_minus_1) / (w * w)
    for j, factor in enumerate(BERNOULLI_TERM_FACTORS):
        if is_power_ratio_near_1:
            total += factor * term_difference
        else:
            total += factor * (term_at_x - term_at_r)
        for m in (2.0 * j + 1.0, 2.0 * j + 2.0):
            # this recurrence in m gives the difference without subtracting the 2 terms
            term_difference = (term_difference * (x + m) + term_at_r * offset) / w
            term_at_x *= (x + m) / w
            term_at_r *= (r + m) / w
    return total
