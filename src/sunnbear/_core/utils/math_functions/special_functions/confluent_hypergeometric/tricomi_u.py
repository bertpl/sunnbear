"""This module holds Tricomi's confluent hypergeometric function, ``U(a, b, x)``, for ``b >= 1`` and ``x > 0``.

Next to 0, ``U(a, b, x)`` has in general a singularity of the kind ``x^(1 - b)``, or ``ln(x)`` for ``b = 1``, and for a
large ``x`` it is about ``x^(-a)``.

`dd_tricomi_u` computes ``U(a, b, x)`` in 1 of 5 regimes, each in double-double arithmetic:

- **polynomial,** where ``a`` or ``a - b + 1`` is 0, -1, -2, ...: ``U`` is then a polynomial, or a polynomial times
  ``x^(1 - b)``;
- **expansion for a large argument** (DLMF 13.7.3), for ``x > 20``, where the terms of its divergent series become small
  enough before they start to grow;
- **connection formula,** for ``x <= 1/2``, or ``x <= 10`` if ``a <= 0``: ``U`` as a combination of 2 power series;
- **Miller's recurrence with Temme's sum,** for every other ``x`` if ``a <= 0``;
- **Miller's recurrence with a Wronskian,** for every other ``x`` if ``a > 0``.

The module `tricomi_u_miller_recurrence` explains Miller's recurrence, and how Temme's sum or a Wronskian completes it.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/13).
"""

import numba

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div,
    dd_div_float,
    dd_mul,
    dd_mul_float,
    dd_power,
    dd_sub,
)

from .helpers import is_nonpositive_integer
from .series import hypergeometric_2f0_series
from .tricomi_u_connection_formula import tricomi_u_by_connection_formula
from .tricomi_u_miller_recurrence import tricomi_u_by_miller_and_temme_sum, tricomi_u_by_miller_and_wronskian

_ONE = DoubleDouble(1.0, 0.0)

# Up to `_EXPANSION_MIN_X`, the smallest term of the expansion's series, which diverges, is too large for most
# parameters.
_EXPANSION_MIN_X = 20.0
# The 2 power series of the connection formula cancel more as x grows, and for a > 0 much more than for a <= 0.
#
# Miller's recurrence needs more steps as x falls. For a <= 0, it also loses digits as x falls, because the terms of
# Temme's sum then cancel.
_CONNECTION_FORMULA_MAX_X = 0.5
_CONNECTION_FORMULA_MAX_X_FOR_NONPOSITIVE_A = 10.0


@numba.njit
def dd_tricomi_u(a: DoubleDouble, b: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return Tricomi's function ``U(a, b, x)`` for ``b >= 1`` and ``x > 0``; not finite where it overflows float64.

    For `a` from -30 to 30, `b` from 1 to 10 and `x` from 2^-45 to 2^42, the relative error is below 1e-17, except next
    to a zero of ``U``: there, the error is at most the effect on ``U`` of a relative change of 1e-20 in `x`.

    These errors hold for a `b` that is a whole number, or lies at least 0.05 from the nearest whole number. Closer to
    a whole number, the error grows in proportion to 1 over the distance.
    """
    one_minus_b = dd_sub(_ONE, b)
    a_minus_b_plus_1 = dd_add(a, one_minus_b)
    if is_nonpositive_integer(a):
        return _tricomi_u_polynomial(int(-a.hi), b, x)
    if is_nonpositive_integer(a_minus_b_plus_1):
        # Kummer's transformation U(a, b, x) = x^(1 - b)*U(a - b + 1, 2 - b, x), DLMF 13.2.40
        polynomial = _tricomi_u_polynomial(int(-a_minus_b_plus_1.hi), dd_add_float(one_minus_b, 1.0), x)
        return dd_mul(polynomial, dd_power(x, one_minus_b))
    if x.hi > _EXPANSION_MIN_X:
        is_converged, series = hypergeometric_2f0_series(a, a_minus_b_plus_1, dd_div(DoubleDouble(-1.0, 0.0), x))
        if is_converged:
            return dd_mul(series, dd_power(x, DoubleDouble(-a.hi, -a.lo)))
    # --- a small or moderate x ------------------
    if a.hi <= 0.0:
        if x.hi <= _CONNECTION_FORMULA_MAX_X_FOR_NONPOSITIVE_A:
            return tricomi_u_by_connection_formula(a, b, x)
        else:
            return tricomi_u_by_miller_and_temme_sum(a, b, x)
    elif x.hi <= _CONNECTION_FORMULA_MAX_X:
        return tricomi_u_by_connection_formula(a, b, x)
    else:
        return tricomi_u_by_miller_and_wronskian(a, b, x)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _tricomi_u_polynomial(m: int, b: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return ``U(-m, b, x)`` for an integer ``m >= 0`` and any real `b`.

    The polynomial is ``(-1)^m`` times the sum over ``s`` from 0 to ``m`` of ``C(m, s)*(b + s)_(m - s)*(-x)^s``
    (DLMF 13.2.7), which Horner's rule evaluates from ``s = m`` down.

    This form holds for every `b`, while ``(-1)^m*(b)_m*M(-m, b, x)``, which is the same polynomial, divides by 0 for a
    `b` of 0, -1, -2, ...
    """
    minus_x = DoubleDouble(-x.hi, -x.lo)
    coefficient = _ONE
    total = _ONE
    for s in range(m - 1, -1, -1):
        # C(m, s) = C(m, s + 1)*(s + 1)/(m - s) and (b + s)_(m - s) = (b + s)*(b + s + 1)_(m - s - 1)
        coefficient = dd_mul(coefficient, dd_mul_float(dd_add_float(b, float(s)), s + 1.0))
        coefficient = dd_div_float(coefficient, float(m - s))
        total = dd_add(dd_mul(total, minus_x), coefficient)
    if m % 2 == 1:
        return DoubleDouble(-total.hi, -total.lo)
    else:
        return total
