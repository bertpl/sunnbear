"""This module holds the gamma function and the difference of 2 of its values, for real arguments.

Both keep their relative accuracy everywhere, also next to each pole at 0, -1, -2, ...: the gamma function within
2 ulps, and the difference also next to an extremum of the gamma function, where its 2 values nearly cancel.

Both functions write ``Gamma(x)`` as ``exp(L)/D``, with ``L`` and ``D`` double-doubles, in 1 of 3 ways by the range of
``x``:

- **from 10 on:** ``L`` is Stirling's series of ``ln Gamma(x)`` (DLMF 5.11.1), and ``D`` is 1;
- **between -20 and 10:** ``Gamma(x) = Gamma(x + n)/(x*(x + 1)*...*(x + n - 1))`` (DLMF 5.5.1), with ``n`` the number
  of steps that takes ``x + n`` to ``[10, 11)``: ``L`` is Stirling's series at ``x + n``, and ``D`` the product. Each
  factor ``x + j`` is a double-double sum that keeps its relative accuracy also next to 0, so a factor next to 0
  carries a pole without loss;
- **up to -20:** the reflection formula ``Gamma(x) = pi/(sin(pi*x)*Gamma(1 - x))`` (DLMF 5.5.3), which needs no
  product of more than 30 factors: ``L`` is the logarithm of its magnitude, and ``D`` its sign.

Of the platform's math library, the functions use only `math.exp`, in `gamma_function`, whose error is below 1 ulp on
the common platforms; numba's `math.gamma` calls the platform's ``tgamma``, whose accuracy differs between platforms.

Sources: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/5), and the
double-double arithmetic of `sunnbear._core.utils.double_double`.
"""

import math
from fractions import Fraction

import numba

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div,
    dd_exp,
    dd_log,
    dd_mul,
    dd_sin_pi,
    dd_sub,
    two_sum,
)

# Each double-double constant holds its value to a relative error of about 2^-106; mpmath computed them at 50 digits.
_HALF_LN_TWO_PI = DoubleDouble(0.9189385332046728, -3.8782941580672414e-17)
_LN_PI = DoubleDouble(1.1447298858494002, 1.0265951162707826e-17)

# From `_STIRLING_MIN` on, Stirling's series gives ln Gamma(x); `_REFLECTION_MAX` is the largest x at which the
# reflection formula gives Gamma(x).
_STIRLING_MIN = 10.0
_REFLECTION_MAX = -20.0
# Above `_GAMMA_MAX_X`, Gamma(x) overflows float64.
_GAMMA_MAX_X = 171.62437695630272

# The Bernoulli numbers B_2 to B_30 (DLMF 24.2.1) give the terms of Stirling's series beyond ln(2*pi)/2:
# B_2k/(2k*(2k - 1)*y^(2k - 1)) for k = 1 to 15. The terms for k = 1 and 2 are summed as double-doubles; from y = 10
# on, the terms for k = 3 to 15 are below 1e-8, and their sum in float64 adds at most about 1e-24 to ln Gamma(y). The
# first term left out, for k = 16, is below 2e-24.
_BERNOULLI_NUMBERS_2_TO_30 = (
    Fraction(1, 6),
    Fraction(-1, 30),
    Fraction(1, 42),
    Fraction(-1, 30),
    Fraction(5, 66),
    Fraction(-691, 2730),
    Fraction(7, 6),
    Fraction(-3617, 510),
    Fraction(43867, 798),
    Fraction(-174611, 330),
    Fraction(854513, 138),
    Fraction(-236364091, 2730),
    Fraction(8553103, 6),
    Fraction(-23749461029, 870),
    Fraction(8615841276005, 14322),
)
_STIRLING_COEFFICIENTS = [b / (2 * k * (2 * k - 1)) for k, b in enumerate(_BERNOULLI_NUMBERS_2_TO_30, start=1)]
_STIRLING_FIRST_COEFFICIENT = DoubleDouble.from_fraction(_STIRLING_COEFFICIENTS[0])
_STIRLING_SECOND_COEFFICIENT = DoubleDouble.from_fraction(_STIRLING_COEFFICIENTS[1])
# `_STIRLING_TAIL_COEFFICIENTS` holds the coefficients for k = 15 down to 3, for Horner's rule in 1/y^2.
_STIRLING_TAIL_COEFFICIENTS = tuple(float(coefficient) for coefficient in reversed(_STIRLING_COEFFICIENTS[2:]))


@numba.njit
def gamma_function(x: float) -> float:
    """Return ``Gamma(x)``, within 2 ulps: NaN at the poles 0, -1, -2, ... and at minus infinity, infinity above 171.62.

    The result is ``exp(L)/D`` from `_gamma_as_exponential_over_divisor`, evaluated as ``q*(1 + L.lo - D.lo/D.hi)``
    with ``q = exp(L.hi)/D.hi``: the platform's `math.exp` of a float64, not `dd_exp`, because a float64 result needs
    only the first order of the 2 corrections, and `dd_exp` costs about 190 ns, which would nearly double the cost of a
    value.
    """
    if _is_pole(DoubleDouble(x, 0.0)):
        return math.nan
    elif x > _GAMMA_MAX_X:
        return math.inf
    else:
        log_numerator, divisor = _gamma_as_exponential_over_divisor(DoubleDouble(x, 0.0))
        q = math.exp(log_numerator.hi) / divisor.hi
        if q == 0.0:
            return q
        else:
            return q + q * (log_numerator.lo - divisor.lo / divisor.hi)


@numba.njit
def gamma_function_difference(u: float, r: float) -> float:
    """Return ``Gamma(r + u) - Gamma(r)`` with full precision, also next to ``u = 0``.

    The sum ``r + u`` is exact as a double-double, and the 2 values of ``Gamma``, each with a relative error below
    1e-23, are subtracted as double-doubles. So the difference keeps its relative accuracy as long as it is above
    about 1e-22 of ``Gamma(r)``, also next to an extremum of the gamma function, where its 2 values nearly cancel.

    The result is NaN where ``r`` or ``r + u`` is a pole, and above 171.62, where ``Gamma`` overflows.
    """
    x = two_sum(r, u)
    root = DoubleDouble(r, 0.0)
    if _is_pole(x) or _is_pole(root) or x.hi > _GAMMA_MAX_X or r > _GAMMA_MAX_X:
        return math.nan
    else:
        return dd_sub(_gamma_double_double(x), _gamma_double_double(root)).hi


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _is_pole(x: DoubleDouble) -> bool:
    """Return whether `x` is NaN, minus infinity, or a pole of the gamma function: an integer of at most 0."""
    if math.isnan(x.hi) or x.hi == -math.inf:
        return True
    else:
        return x.lo == 0.0 and x.hi <= 0.0 and x.hi == math.floor(x.hi)


@numba.njit
def _gamma_double_double(x: DoubleDouble) -> DoubleDouble:
    """Return ``Gamma(x)`` as a double-double, for an `x` up to 171.62 that `_is_pole` rejects.

    The relative error is below 1e-23, mostly that of Stirling's series; the result is 0 below about -184, where
    ``Gamma(x)`` underflows float64.
    """
    log_numerator, divisor = _gamma_as_exponential_over_divisor(x)
    return dd_div(dd_exp(log_numerator), divisor)


@numba.njit
def _gamma_as_exponential_over_divisor(x: DoubleDouble) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``L`` and ``D`` with ``Gamma(x) = exp(L)/D``, for an `x` up to 171.62 that `_is_pole` rejects.

    The module docstring describes the 3 ranges of `x`; ``D`` is 1 from 10 on, the product of the factors ``x + j``
    between -20 and 10, and the sign of ``Gamma(x)`` up to -20.
    """
    if x.hi >= _STIRLING_MIN:
        return _log_gamma_stirling(x), DoubleDouble(1.0, 0.0)
    elif x.hi > _REFLECTION_MAX:
        # --- Gamma(x + n)/(x*(x + 1)*...*(x + n - 1)) -------
        n = math.ceil(_STIRLING_MIN - x.hi)
        product = DoubleDouble(1.0, 0.0)
        for j in range(n):
            product = dd_mul(product, dd_add_float(x, float(j)))
        return _log_gamma_stirling(dd_add_float(x, float(n))), product
    else:
        # --- pi/(sin(pi*x)*Gamma(1 - x)) --------------------
        # Through its logarithm, the result stays finite where Gamma(1 - x) overflows and Gamma(x) does not.
        sine = dd_sin_pi(x)
        sign = math.copysign(1.0, sine.hi)
        abs_sine = DoubleDouble(sign * sine.hi, sign * sine.lo)
        one_minus_x = dd_add_float(DoubleDouble(-x.hi, -x.lo), 1.0)
        log_abs_gamma = dd_sub(dd_sub(_LN_PI, dd_log(abs_sine)), _log_gamma_stirling(one_minus_x))
        return log_abs_gamma, DoubleDouble(sign, 0.0)


@numba.njit
def _log_gamma_stirling(y: DoubleDouble) -> DoubleDouble:
    """Return ``ln Gamma(y)`` for ``y >= 10``, from Stirling's series (DLMF 5.11.1), with an absolute error of 3e-24.

    The terms ``(y - 1/2)*ln(y) - y + ln(2*pi)/2`` and the series' first 2 terms in ``1/y`` are double-doubles; the
    higher terms, below 1e-8, are summed in float64.
    """
    value = dd_add(dd_sub(dd_mul(dd_add_float(y, -0.5), dd_log(y)), y), _HALF_LN_TWO_PI)
    inverse = dd_div(DoubleDouble(1.0, 0.0), y)
    inverse_squared = dd_mul(inverse, inverse)
    first_terms = dd_mul(
        inverse, dd_add(_STIRLING_FIRST_COEFFICIENT, dd_mul(_STIRLING_SECOND_COEFFICIENT, inverse_squared))
    )
    z = inverse_squared.hi
    tail = 0.0
    for coefficient in _STIRLING_TAIL_COEFFICIENTS:
        tail = tail * z + coefficient
    return dd_add_float(dd_add(value, first_terms), tail * z * z * inverse.hi)
