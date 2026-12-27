"""This module holds the Riemann-Siegel theta function, ``theta(t) = Im(ln(Gamma(1/4 + i*t/2))) - t*ln(pi)/2``."""

from fractions import Fraction

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
    DoubleDouble,
    dd_add_float,
    dd_div,
    dd_log,
    dd_mul,
    dd_sub,
    dd_sub_float,
)
from sunnbear._core.utils.math_functions.special_functions.gamma.bernoulli_numbers import BERNOULLI_NUMBERS_B2_B4_TO_B30

from .cosine_and_sine import DD_TWO_PI

# From this t on, the terms in `_SERIES_COEFFICIENTS` leave an error below 1e-19 in theta.
LOWEST_T_OF_THETA_SERIES = 14.0
# The terms of the asymptotic series are (1 - 2^(1 - 2k))*|B_2k|/(4k*(2k - 1))*t^(1 - 2k), for k from 1 on, with B_2k a
# Bernoulli number.
_SERIES_COEFFICIENTS = tuple(
    float((1 - Fraction(1, 2 ** (2 * k - 1))) * abs(b) / (4 * k * (2 * k - 1)))
    for k, b in enumerate(BERNOULLI_NUMBERS_B2_B4_TO_B30[:8], start=1)
)
_DD_PI_OVER_8 = DoubleDouble(DD_PI.hi / 8.0, DD_PI.lo / 8.0)


@numba.njit
def riemann_siegel_theta_and_remainder(t: DoubleDouble) -> tuple[DoubleDouble, float]:
    """Return ``theta(t)`` for ``t >= 14``, and its remainder ``theta(t) - (t*ln(t/(2*pi))/2 - t/2 - pi/8)``.

    The remainder is the sum of the asymptotic series of ``theta``, about ``1/(48*t)``.

    The absolute error of ``theta`` is at most about 3e-19, plus about 1e-31 of its value.
    """
    # --- the asymptotic series ------------------
    inverse_t = 1.0 / t.hi
    remainder = 0.0
    for k in range(len(_SERIES_COEFFICIENTS) - 1, -1, -1):
        remainder = remainder * inverse_t * inverse_t + _SERIES_COEFFICIENTS[k]
    remainder *= inverse_t

    # --- theta ----------------------------------
    half_t = DoubleDouble(0.5 * t.hi, 0.5 * t.lo)
    leading_terms = dd_sub(dd_mul(half_t, dd_sub_float(dd_log(dd_div(t, DD_TWO_PI)), 1.0)), _DD_PI_OVER_8)
    return dd_add_float(leading_terms, remainder), remainder
