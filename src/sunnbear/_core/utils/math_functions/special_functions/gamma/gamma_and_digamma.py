"""This module holds the gamma function, its logarithm and its reciprocal, and the digamma function.

It holds 2 groups of functions:

- **functions of float64 values:** `gamma_function`, `gamma_function_difference`, `approximate_digamma` and
  `reciprocal_gamma_of_sum`;
- **functions of a double-double that return a double-double,** with the prefix ``dd_``: `dd_gamma_function`,
  `dd_log_abs_gamma`, `dd_reciprocal_gamma` and `dd_digamma`. The difference of 2 of their values, or of a value and
  a constant, keeps its accuracy where the 2 nearly cancel.

`gamma_function` and `gamma_function_difference` keep their relative accuracy, also next to each pole at 0, -1, -2, ...:

- `gamma_function` is within 2 ulps;
- `gamma_function_difference` keeps it as long as the difference is above about 1e-22 of the 2 values of ``Gamma``, also
  next to an extremum of the gamma function, where those values nearly cancel.

The gamma function and its logarithm, and its reciprocal above -20, come from ``Gamma(x) = exp(L)/D``, with ``L`` and
``D`` double-doubles, in 1 of 3 ways, depending on the range of ``x``:

- **from 10 on:** ``L`` is Stirling's series of ``ln Gamma(x)`` (DLMF 5.11.1), and ``D`` is 1;
- **between -20 and 10:** ``Gamma(x) = Gamma(x + n)/(x*(x + 1)*...*(x + n - 1))`` (DLMF 5.5.1), with ``n`` the smallest
  integer that puts ``x + n`` in ``[10, 11)``: ``L`` is Stirling's series at ``x + n``, and ``D`` the product. Each
  factor ``x + j`` is a double-double sum that keeps its relative accuracy also next to 0, so next to a pole, where 1
  factor is close to 0, the product keeps its relative accuracy;
- **up to -20:** the reflection formula ``Gamma(x) = pi/(sin(pi*x)*Gamma(1 - x))`` (DLMF 5.5.3), because ``1 - x``
  lies above 10, where Stirling's series applies directly, while the product would need more than 30 factors: ``L`` is
  the logarithm of ``|Gamma(x)|``, and ``D`` the sign of ``Gamma(x)``.

`dd_digamma` splits the x-axis in the same way: into its own asymptotic series, a recurrence that leads to it, and a
reflection formula.

The module does not use numba's `math.gamma`, because it calls the platform's ``tgamma``, whose accuracy differs
between platforms. Of the platform's math library, `gamma_function` uses only `math.exp`, whose error is below 1 ulp
on the common platforms.

Sources:

- the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/5);
- the double-double arithmetic of `sunnbear._core.utils.double_double`;
- Boost.Math's ``struve.hpp``, for the correction of a rounded argument in `reciprocal_gamma_of_sum`.
"""

import math

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
    DoubleDouble,
    PowerSeries,
    dd_add,
    dd_add_float,
    dd_div,
    dd_exp,
    dd_log,
    dd_mul,
    dd_mul_float,
    dd_sin_pi,
    dd_sub,
    evaluate_power_series,
    two_sum,
)

from .bernoulli_numbers import BERNOULLI_NUMBERS_B2_B4_TO_B30

# Each double-double constant holds its value to a relative error of about 2^-106; mpmath computed them at 50 digits.
_HALF_LN_TWO_PI = DoubleDouble(0.9189385332046728, -3.8782941580672414e-17)
_LN_PI = DoubleDouble(1.1447298858494002, 1.0265951162707826e-17)
_ONE = DoubleDouble(1.0, 0.0)

# From `_ASYMPTOTIC_MIN_X` on, the asymptotic series give ln Gamma(x) and psi(x); `_REFLECTION_MAX_X` is the largest x
# at which the reflection formulas give Gamma(x) and psi(x).
_ASYMPTOTIC_MIN_X = 10.0
_REFLECTION_MAX_X = -20.0
# Above `_GAMMA_MAX_X`, Gamma(x) overflows float64.
_GAMMA_MAX_X = 171.62437695630272

# The terms of Stirling's series beyond ln(2*pi)/2 are B_2k/(2k*(2k - 1)*y^(2k - 1)), for k = 1 to 15. From y = 10 on,
# the first term left out, for k = 16, is below 2e-24. `_STIRLING_SERIES` is the sum of these terms times y, as a series
# in powers of 1/y^2.
_STIRLING_SERIES = PowerSeries.from_fractions(
    [b / (2 * k * (2 * k - 1)) for k, b in enumerate(BERNOULLI_NUMBERS_B2_B4_TO_B30, start=1)], n_double_double=2
)
# The asymptotic series of the digamma function subtracts the terms B_2k/(2k*y^(2k)), for k = 1 to 15, from
# ln(y) - 1/(2*y). From y = 10 on, the first term left out, for k = 16, is below 5e-24. `_DIGAMMA_SERIES` is the sum of
# these terms times y^2, as a series in powers of 1/y^2.
_DIGAMMA_SERIES = PowerSeries.from_fractions(
    [b / (2 * k) for k, b in enumerate(BERNOULLI_NUMBERS_B2_B4_TO_B30, start=1)], n_double_double=2
)


@numba.njit
def gamma_function(x: float) -> float:
    """Return ``Gamma(x)``, within 2 ulps: NaN at the poles 0, -1, -2, ... and at minus infinity, infinity above 171.62.

    The result is 0 below about -184, where ``Gamma(x)`` underflows float64.

    The result is ``exp(L)/D`` from `_gamma_as_exponential_over_divisor`, evaluated as ``q*(1 + L.lo - D.lo/D.hi)``
    with ``q = exp(L.hi)/D.hi``. ``q`` uses the platform's `math.exp` of a float64, not `dd_exp`: a float64 result
    needs only the first-order terms of the 2 corrections, and `dd_exp` would nearly double the time per call.
    """
    if _is_gamma_undefined(DoubleDouble(x, 0.0)):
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
    about 1e-22 of ``Gamma(r)``, also next to an extremum of the gamma function, where the 2 values of ``Gamma`` nearly
    cancel.

    The result is NaN where ``r`` or ``r + u`` is NaN, minus infinity or a pole, and above 171.62, where ``Gamma``
    overflows.
    """
    x = two_sum(r, u)
    root = DoubleDouble(r, 0.0)
    if _is_gamma_undefined(x) or _is_gamma_undefined(root) or x.hi > _GAMMA_MAX_X or r > _GAMMA_MAX_X:
        return math.nan
    else:
        return dd_sub(dd_gamma_function(x), dd_gamma_function(root)).hi


@numba.njit
def approximate_digamma(y: float) -> float:
    """Return the digamma function ``psi(y)`` for ``y > 0``, within about 1e-9 times ``max(|psi(y)|, 1)``.

    The recurrence ``psi(y) = psi(y + 1) - 1/y`` (DLMF 5.5.2) moves ``y`` up to at least 8, where the asymptotic series
    of DLMF 5.11.2 applies. The function serves the first-order correction of a rounded argument of `gamma_function`;
    that correction needs only a few digits.
    """
    shift = 0.0
    while y < 8.0:
        shift -= 1.0 / y
        y += 1.0
    w = 1.0 / (y * y)
    return shift + math.log(y) - 0.5 / y - w * (1.0 / 12.0 - w * (1.0 / 120.0 - w / 252.0))


# `reciprocal_gamma_of_sum` is ported from C++ code under the Boost Software License 1.0, (C) Copyright Nick Thompson
# 2026; THIRD_PARTY_NOTICES.md holds that code's copyright and license notice.
@numba.njit
def reciprocal_gamma_of_sum(a: float, b: float) -> float:
    """Return ``1/Gamma(a + b)`` for ``a + b > 0``, with the rounding error of ``a + b`` corrected to first order.

    With ``s`` the float64 nearest to ``a + b`` and ``ds = a + b - s``, the result is ``(1 - ds*psi(s))/Gamma(s)``,
    from the derivative ``-psi/Gamma`` of ``1/Gamma``, as Boost.Math's ``struve.hpp`` corrects a rounded order in its
    function ``scale``.
    """
    a_plus_b = two_sum(a, b)
    return (1.0 - a_plus_b.lo * approximate_digamma(a_plus_b.hi)) / gamma_function(a_plus_b.hi)


@numba.njit
def dd_gamma_function(x: DoubleDouble) -> DoubleDouble:
    """Return ``Gamma(x)`` as a double-double, for an `x` up to 171.62 that is no pole.

    The relative error is below 1e-23, mostly that of Stirling's series, as long as ``|Gamma(x)|`` is above 1e-300. A
    smaller result loses digits, and is 0 below about -184, where ``Gamma(x)`` underflows float64.
    """
    log_numerator, divisor = _gamma_as_exponential_over_divisor(x)
    return dd_div(dd_exp(log_numerator), divisor)


@numba.njit
def dd_log_abs_gamma(x: DoubleDouble) -> DoubleDouble:
    """Return ``ln|Gamma(x)|`` as a double-double, for a finite `x` that is no pole.

    The absolute error is below 1e-23, plus a relative error of a few times 2^-106.
    """
    log_numerator, divisor = _gamma_as_exponential_over_divisor(x)
    sign = math.copysign(1.0, divisor.hi)
    return dd_sub(log_numerator, dd_log(DoubleDouble(sign * divisor.hi, sign * divisor.lo)))


@numba.njit
def dd_reciprocal_gamma(x: DoubleDouble) -> DoubleDouble:
    """Return ``1/Gamma(x)`` as a double-double, for an `x` from -170 up; the result is 0 at 0, -1, -2, ...

    The relative error is below 1e-23, also next to those zeros. A result below 1e-300 loses digits, and is 0 above
    about 178, where ``1/Gamma(x)`` underflows float64.

    - **Above -20,** the result is ``D*exp(-L)``, with the ``L`` and ``D`` of the module docstring; next to a zero, the
      product ``D`` holds that zero as 1 of its factors.
    - **Up to -20,** the result is ``sin(pi*x)*Gamma(1 - x)/pi`` (DLMF 5.5.3).
    """
    if x.hi > _REFLECTION_MAX_X:
        log_numerator, divisor = _gamma_as_exponential_over_divisor(x)
        return dd_mul(divisor, dd_exp(DoubleDouble(-log_numerator.hi, -log_numerator.lo)))
    else:
        return dd_mul(dd_sin_pi(x), dd_exp(dd_sub(_log_gamma_stirling(dd_sub(_ONE, x)), _LN_PI)))


@numba.njit
def dd_digamma(x: DoubleDouble) -> DoubleDouble:
    """Return the digamma function ``psi(x)`` as a double-double, for a finite `x` that is no pole.

    The absolute error is below 1e-23, plus a few times 2^-106 of the largest term. The result is therefore accurate
    also next to the zeros of ``psi``, where the terms nearly cancel.

    - **From 10 on,** the result is the asymptotic series (DLMF 5.11.2).
    - **Between -20 and 10,** the recurrence ``psi(x) = psi(x + 1) - 1/x`` (DLMF 5.5.2) moves `x` into ``[10, 11)``.
    - **Up to -20,** the result is ``psi(1 - x) - pi*cos(pi*x)/sin(pi*x)`` (DLMF 5.5.4), with ``cos(pi*x)`` as
      ``sin(pi*(x + 1/2))``.
    """
    if x.hi >= _ASYMPTOTIC_MIN_X:
        return _digamma_asymptotic(x)
    elif x.hi > _REFLECTION_MAX_X:
        n = math.ceil(_ASYMPTOTIC_MIN_X - x.hi)
        value = _digamma_asymptotic(dd_add_float(x, float(n)))
        for j in range(n):
            value = dd_sub(value, dd_div(_ONE, dd_add_float(x, float(j))))
        return value
    else:
        cotangent = dd_div(dd_sin_pi(dd_add_float(x, 0.5)), dd_sin_pi(x))
        return dd_sub(_digamma_asymptotic(dd_sub(_ONE, x)), dd_mul(DD_PI, cotangent))


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _is_gamma_undefined(x: DoubleDouble) -> bool:
    """Return whether ``Gamma(x)`` is undefined: `x` is NaN, minus infinity, or a pole at an integer of at most 0."""
    if math.isnan(x.hi) or x.hi == -math.inf:
        return True
    else:
        return x.lo == 0.0 and x.hi <= 0.0 and x.hi == math.floor(x.hi)


@numba.njit
def _gamma_as_exponential_over_divisor(x: DoubleDouble) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``L`` and ``D`` with ``Gamma(x) = exp(L)/D``, for a finite `x`; ``D`` is 0 at a pole above -20.

    The module docstring describes ``L`` and ``D`` in each of the 3 ranges of `x`. Up to -20, `x` must not be a pole.
    """
    if x.hi >= _ASYMPTOTIC_MIN_X:
        return _log_gamma_stirling(x), _ONE
    elif x.hi > _REFLECTION_MAX_X:
        # --- between -20 and 10: the product ----
        n = math.ceil(_ASYMPTOTIC_MIN_X - x.hi)
        product = DoubleDouble(1.0, 0.0)
        for j in range(n):
            product = dd_mul(product, dd_add_float(x, float(j)))
        return _log_gamma_stirling(dd_add_float(x, float(n))), product
    else:
        # --- up to -20: the reflection formula --
        # L is the logarithm of |Gamma(x)|, so it stays finite where Gamma(1 - x) overflows and Gamma(x) does not.
        sine = dd_sin_pi(x)
        sign = math.copysign(1.0, sine.hi)
        abs_sine = DoubleDouble(sign * sine.hi, sign * sine.lo)
        log_abs_gamma = dd_sub(dd_sub(_LN_PI, dd_log(abs_sine)), _log_gamma_stirling(dd_sub(_ONE, x)))
        return log_abs_gamma, DoubleDouble(sign, 0.0)


@numba.njit
def _log_gamma_stirling(y: DoubleDouble) -> DoubleDouble:
    """Return ``ln Gamma(y)`` for ``y >= 10``, from Stirling's series (DLMF 5.11.1), with an absolute error of 3e-24.

    The terms ``(y - 1/2)*ln(y) - y + ln(2*pi)/2`` and the series' first 2 terms in ``1/y`` are double-doubles; the
    higher terms, below 1e-8, are summed in float64, which adds at most about 1e-24 to the error of the result.
    """
    leading_terms = dd_add(dd_sub(dd_mul(dd_add_float(y, -0.5), dd_log(y)), y), _HALF_LN_TWO_PI)
    inverse = dd_div(_ONE, y)
    series = dd_mul(evaluate_power_series(_STIRLING_SERIES, dd_mul(inverse, inverse)), inverse)
    return dd_add(leading_terms, series)


@numba.njit
def _digamma_asymptotic(y: DoubleDouble) -> DoubleDouble:
    """Return ``psi(y)`` for ``y >= 10``, from its asymptotic series (DLMF 5.11.2), with an absolute error of 5e-24.

    As in `_log_gamma_stirling`, the higher terms of the series are summed in float64.
    """
    inverse = dd_div(_ONE, y)
    inverse_squared = dd_mul(inverse, inverse)
    series = dd_mul(evaluate_power_series(_DIGAMMA_SERIES, inverse_squared), inverse_squared)
    return dd_sub(dd_sub(dd_log(y), dd_mul_float(inverse, 0.5)), series)
