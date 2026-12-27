"""This module holds the polygamma function, the derivatives of the digamma function ``psi``.

The nth derivative ``psi^(n)`` has a pole at 0 and at every negative integer:

- for an odd ``n``, it is positive, and goes to infinity on both sides of each pole;
- for an even ``n``, it changes sign at each pole, and is negative right of 0.

For a large ``x``, it goes to 0 about as ``(n - 1)!/x^n`` in magnitude.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/5.15).
"""

import math
from fractions import Fraction

import numba

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    PowerSeries,
    dd_add,
    dd_add_float,
    dd_div,
    dd_mul,
    dd_mul_float,
    evaluate_power_series,
)

from .bernoulli_numbers import BERNOULLI_NUMBERS_B2_B4_TO_B30

# Up to this order, `dd_polygamma` is finite at a distance of 2^-120 from a pole, where it is about n!*2^(120*(n + 1)).
HIGHEST_POLYGAMMA_ORDER = 7

_ONE = DoubleDouble(1.0, 0.0)
# From this y on, the asymptotic series gives psi^(n)(y).
_ASYMPTOTIC_MIN_Y = 20.0


# ==================================================================================================
#  The asymptotic series
# ==================================================================================================
def _asymptotic_series(n: int) -> PowerSeries:
    """Return the terms with a Bernoulli number in the asymptotic series of ``psi^(n)(y)``, in powers of ``1/y^2``.

    Divided by ``(-1)^(n + 1)*n!/y^n``, the terms are ``(2*k + n - 1)!/((2*k)!*n!)*B_2k/y^(2*k)``, for k = 1 to 15. The
    function returns their sum times ``y^2``, so that the returned power series starts at its constant term. From
    ``y = 20`` on, the first term left out, for k = 16, is below 2e-26.
    """
    return PowerSeries.from_fractions(
        [
            b * Fraction(math.factorial(2 * k + n - 1), math.factorial(2 * k) * math.factorial(n))
            for k, b in enumerate(BERNOULLI_NUMBERS_B2_B4_TO_B30, start=1)
        ],
        # from y = 20 on, the rounding errors of the other coefficients, which are float64s, are far below 1e-25
        n_double_double=6,
    )


_ASYMPTOTIC_SERIES_PER_ORDER = tuple(_asymptotic_series(n) for n in range(1, HIGHEST_POLYGAMMA_ORDER + 1))


# ==================================================================================================
#  The polygamma function
# ==================================================================================================
@numba.njit
def dd_polygamma(n: int, x: DoubleDouble) -> DoubleDouble:
    """Return ``psi^(n)(x)`` as a double-double, for a finite `x` that is no pole.

    The order ``n`` is an integer from 1 to `HIGHEST_POLYGAMMA_ORDER`.

    The relative error is below 1e-25, also next to a pole, except next to a zero of ``psi^(n)``, where the terms nearly
    cancel: there, the absolute error is below 1e-25 of the largest term.

    ``psi^(n)(x)`` is ``(-1)^(n + 1)*n!`` times the sum of 2 parts:

    - **the recurrence** (DLMF 5.15.5) adds ``1/(x + j)^(n + 1)`` for each step ``j`` that moves `x` up to a ``y`` of at
      least 20. An `x` far left of 0 therefore takes many steps;
    - **the asymptotic series** at ``y`` (DLMF 5.15.9) is ``(1/n + 1/(2*y) + s)/y^n``, with ``s`` the sum of the terms
      that hold a Bernoulli number.
    """
    # --- the recurrence -------------------------
    y = x
    total = DoubleDouble(0.0, 0.0)
    while y.hi < _ASYMPTOTIC_MIN_Y:
        total = dd_add(total, _reciprocal_of_power(y, n + 1))
        y = dd_add_float(y, 1.0)

    # --- the asymptotic series ------------------
    inverse = dd_div(_ONE, y)
    inverse_squared = dd_mul(inverse, inverse)
    s = dd_mul(evaluate_power_series(_ASYMPTOTIC_SERIES_PER_ORDER[n - 1], inverse_squared), inverse_squared)
    leading_terms = dd_add(dd_div(_ONE, DoubleDouble(1.0 * n, 0.0)), dd_mul_float(inverse, 0.5))
    total = dd_add(total, dd_mul(dd_add(leading_terms, s), _reciprocal_of_power(y, n)))

    # --- (-1)^(n + 1)*n! ------------------------
    factor = -1.0
    for i in range(1, n + 1):
        factor *= -i
    return dd_mul_float(total, factor)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _reciprocal_of_power(x: DoubleDouble, p: int) -> DoubleDouble:
    """Return ``1/x^p`` for an integer ``p`` above 0."""
    inverse = dd_div(_ONE, x)
    value = inverse
    for _ in range(p - 1):
        value = dd_mul(value, inverse)
    return value
