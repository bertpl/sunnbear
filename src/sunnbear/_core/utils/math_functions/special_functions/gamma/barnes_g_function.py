"""This module holds the Barnes G function, the entire function with ``G(x + 1) = Gamma(x)*G(x)`` and ``G(1) = 1``.

At an integer ``n > 1``, ``G(n)`` is the product of the factorials ``1!*2!*...*(n - 2)!``. ``G`` has a zero at 0 and
at each negative integer; the zero at ``-n`` has the order ``n + 1``.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/5.17).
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
    dd_exp,
    dd_log,
    dd_mul,
    dd_mul_float,
    dd_sub,
    evaluate_power_series,
)

from .bernoulli_numbers import BERNOULLI_NUMBERS_B2_B4_TO_B30
from .gamma_and_digamma import dd_log_abs_gamma, dd_reciprocal_gamma

# `_LN_GLAISHER` is the logarithm of Glaisher's constant A = 1.2824...; mpmath computed it at 50 digits, and it holds
# its value to a relative error of about 2^-106.
_LN_GLAISHER = DoubleDouble(0.24875447703378425, 7.755882066780179e-18)
_ONE_TWELFTH = DoubleDouble.from_fraction(Fraction(1, 12))

# From `_ASYMPTOTIC_MIN_X` on, the asymptotic series gives ln G(x).
_ASYMPTOTIC_MIN_X = 10.0
# The series in the asymptotic expansion of ln G(z + 1) has the terms B_(2k+2)/(2k*(2k + 1)*(2k + 2)*z^(2k)), for k = 1
# to 14. From z = 9 on, the first term left out, for k = 15, is below 2e-23.
#
# `_ASYMPTOTIC_SERIES` is the sum of these terms times z^2, as a series in powers of 1/z^2.
_ASYMPTOTIC_SERIES = PowerSeries.from_fractions(
    [b / (2 * k * (2 * k + 1) * (2 * k + 2)) for k, b in enumerate(BERNOULLI_NUMBERS_B2_B4_TO_B30[1:], start=1)],
    n_double_double=2,
)


@numba.njit
def dd_barnes_g_function(x: DoubleDouble) -> DoubleDouble:
    """Return the Barnes G function ``G(x)`` as a double-double.

    From ``x = -24`` up, the relative error is below 1e-20, also next to the zeros at 0, -1, -2, ..., where the result
    is 0. The result is infinity above 28.48, and infinity or NaN where ``G(x)`` overflows far left of 0.

    For an `x` below 10, the function applies 2 recurrences that go down from ``x + n`` to `x` in steps of 1, with ``n``
    the smallest integer for which ``x + n`` is at least 10:

    - ``1/Gamma(y) = y/Gamma(y + 1)`` (DLMF 5.5.1);
    - ``G(y) = G(y + 1)/Gamma(y)`` (DLMF 5.17.1).

    The result is therefore ``G(x + n)`` times ``1/Gamma(x + k)`` for each ``k`` from 0 to ``n - 1``.

    The zero at ``-k`` comes from the factor ``x + k``, which is exact. That factor occurs in ``k + 1`` of those
    reciprocals, from ``1/Gamma(x)`` to ``1/Gamma(x + k)``, so the zero has the order ``k + 1``.
    """
    if x.hi >= _ASYMPTOTIC_MIN_X:
        return dd_exp(_log_barnes_g_asymptotic(x))
    else:
        n = math.ceil(_ASYMPTOTIC_MIN_X - x.hi)
        x_plus_n = dd_add_float(x, float(n))
        reciprocal_gamma = dd_reciprocal_gamma(x_plus_n)
        value = dd_exp(_log_barnes_g_asymptotic(x_plus_n))
        for k in range(n - 1, -1, -1):
            # `reciprocal_gamma` becomes 1/Gamma(x + k), and `value` becomes G(x + k)
            reciprocal_gamma = dd_mul(reciprocal_gamma, dd_add_float(x, float(k)))
            value = dd_mul(value, reciprocal_gamma)
            if value.hi == 0.0 or not math.isfinite(value.hi):
                # no later step makes `value` finite and nonzero again; without this return, an `x` far left of 0
                # takes 1 step per integer
                return value
        return value


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _log_barnes_g_asymptotic(x: DoubleDouble) -> DoubleDouble:
    """Return ``ln G(x)`` for ``x >= 10``, from its asymptotic expansion, with an absolute error of 2e-23.

    With ``z = x - 1`` and ``A`` Glaisher's constant, the expansion is
    ``z^2/4 + z*ln(Gamma(x)) - (z*(z + 1)/2 + 1/12)*ln(z) - ln(A)`` plus a series in ``1/z^2`` (DLMF 5.17.5).
    """
    z = dd_add_float(x, -1.0)
    z_squared = dd_mul(z, z)
    factor_of_log_z = dd_add(dd_mul_float(dd_mul(z, x), 0.5), _ONE_TWELFTH)
    leading_terms = dd_sub(
        dd_add(dd_mul_float(z_squared, 0.25), dd_mul(z, dd_log_abs_gamma(x))),
        dd_add(dd_mul(factor_of_log_z, dd_log(z)), _LN_GLAISHER),
    )
    inverse_squared = dd_div(DoubleDouble(1.0, 0.0), z_squared)
    series = dd_mul(evaluate_power_series(_ASYMPTOTIC_SERIES, inverse_squared), inverse_squared)
    return dd_add(leading_terms, series)
