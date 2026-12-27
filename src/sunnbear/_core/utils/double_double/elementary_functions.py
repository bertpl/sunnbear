"""This module holds the elementary functions of double-doubles: square root, exponential, logarithm, power and sine.

Each function takes normalized double-doubles and returns one, with a relative error of a few times 2^-106 over its
whole domain, except where its docstring says otherwise.

Where a value comes close to the subnormal range, below about 2^-969, its ``lo`` part loses digits.

`dd_exp`, `dd_log` and `dd_sin_pi` reduce their argument to a small interval and sum a Taylor series there, from the
NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov):

- ``exp``: DLMF 4.2.19;
- ``ln``, in powers of ``(z - 1)/(z + 1)``: DLMF 4.6.4;
- ``sin`` and ``cos``: DLMF 4.19.1 and 4.19.2.
"""

import math
from fractions import Fraction

import numba

from .arithmetic import dd_add, dd_add_float, dd_div, dd_mul, dd_sub, dd_sub_float
from .double_double import DD_PI, DoubleDouble
from .error_free_transformations import fast_two_sum, two_product, two_sum
from .power_series import PowerSeries, evaluate_power_series

# `_LN2_1 + _LN2_2 + _LN2_3` hold ln(2) to a relative error of about 2^-160, each the float64 nearest to ln(2) minus
# the sum of the earlier ones: `dd_exp` subtracts up to 1075 times ln(2), and a double-double ln(2) would leave an
# error of about 2^-97 in the reduced argument.
_HALF = DoubleDouble(0.5, 0.0)
_LN2_1 = 0.6931471805599453
_LN2_2 = 2.3190468138462996e-17
_LN2_3 = 5.707708438416212e-34
_INVERSE_LN2 = 1.4426950408889634
_SQRT_HALF = 0.7071067811865476

# exp(x) is infinite above the logarithm of the largest float64, and rounds to 0 below the logarithm of half the
# smallest subnormal float64, -745.13. `_EXP_UNDERFLOW_THRESHOLD` lies a little below -745.13; for arguments between
# the 2 values, the full computation returns 0.
_EXP_OVERFLOW_THRESHOLD = 709.782712893384
_EXP_UNDERFLOW_THRESHOLD = -745.2
# `dd_exp` sums its series at r/2^_N_HALVINGS, where r = x - k*ln(2) for the integer k nearest to x/ln(2), and
# doubles that argument _N_HALVINGS times to get e^r - 1.
_N_HALVINGS = 4
_TWO_POW_MINUS_N_HALVINGS = 2.0**-_N_HALVINGS

_TWO_POW_52 = 2.0**52  # every float64 at or above 2^52 is an integer
_TWO_POW_53 = 2.0**53  # every float64 at or above 2^53 is an even integer

# Each series switches from double-double to float64 coefficients where its terms fall below about 2^-56 of the
# series' value on its interval, so that float64 arithmetic for the higher terms adds less than 2^-106 to the error;
# the series is truncated where its terms fall below 2^-110.
# - (exp(s) - 1)/s = sum of s^n/(n + 1)!, for |s| <= ln(2)/2/2^_N_HALVINGS = 0.0217;
# - atanh(s)/s = sum of w^k/(2k + 1), for w = s^2 <= 0.0295, with s = (y - 1)/(y + 1) and y in [sqrt(1/2), sqrt(2));
# - sin(t)/t = sum of (-1)^k*w^k/(2k + 1)! and cos(t) = sum of (-1)^k*w^k/(2k)!, for w = t^2 <= (pi/4)^2.
_EXPM1_SERIES = PowerSeries.from_fractions([Fraction(1, math.factorial(n + 1)) for n in range(14)], n_double_double=8)
_ATANH_SERIES = PowerSeries.from_fractions([Fraction(1, 2 * k + 1) for k in range(22)], n_double_double=11)
_SIN_SERIES = PowerSeries.from_fractions(
    [Fraction((-1) ** k, math.factorial(2 * k + 1)) for k in range(15)], n_double_double=9
)
_COS_SERIES = PowerSeries.from_fractions(
    [Fraction((-1) ** k, math.factorial(2 * k)) for k in range(15)], n_double_double=9
)


@numba.njit
def dd_sqrt(x: DoubleDouble) -> DoubleDouble:
    """Return the square root of `x`: 0 and infinity for 0 and infinity, NaN below 0.

    One Newton step from the float64 root ``s`` of ``x.hi`` doubles the number of correct bits of ``s``: the result is
    ``s + (x - s^2)/(2*s)``, with ``s^2`` exact through `two_product`.
    """
    if 0.0 < x.hi < math.inf:
        s = math.sqrt(x.hi)
        remainder = dd_sub(x, two_product(s, s))
        return fast_two_sum(s, remainder.hi / (2.0 * s))
    elif x.hi == 0.0 or x.hi == math.inf:
        return DoubleDouble(x.hi, 0.0)
    else:
        return DoubleDouble(math.nan, math.nan)


@numba.njit
def dd_exp(x: DoubleDouble) -> DoubleDouble:
    """Return ``e^x``: infinite where it overflows float64, and 0 where it is below half the smallest subnormal.

    ``x = k*ln(2) + r`` with an integer ``k`` and ``|r| <= ln(2)/2``, so that ``e^x = 2^k * e^r``. The series of
    ``e^s - 1`` at ``s = r/2^_N_HALVINGS`` and `_N_HALVINGS` squarings of the form
    ``e^(2*s) - 1 = (e^s - 1)*(e^s - 1 + 2)`` give ``e^r - 1`` with about the relative error of the series alone.

    A result below about 2^-969 loses digits in its ``lo`` part, and a result below the smallest normal float64 in its
    ``hi`` part too.
    """
    if math.isnan(x.hi):
        return DoubleDouble(math.nan, math.nan)
    elif x.hi > _EXP_OVERFLOW_THRESHOLD:
        return DoubleDouble(math.inf, 0.0)
    elif x.hi < _EXP_UNDERFLOW_THRESHOLD:
        return DoubleDouble(0.0, 0.0)
    else:
        # --- r = x - k*ln(2) --------------------
        k = float(math.floor(x.hi * _INVERSE_LN2 + 0.5))
        r = dd_sub(x, two_product(k, _LN2_1))
        r = dd_sub(r, two_product(k, _LN2_2))
        r = dd_sub_float(r, k * _LN2_3)

        # --- e^r - 1 ----------------------------
        s = DoubleDouble(r.hi * _TWO_POW_MINUS_N_HALVINGS, r.lo * _TWO_POW_MINUS_N_HALVINGS)
        expm1 = dd_mul(evaluate_power_series(_EXPM1_SERIES, s), s)
        for _ in range(_N_HALVINGS):
            expm1 = dd_mul(expm1, dd_add_float(expm1, 2.0))

        # --- 2^k * e^r --------------------------
        return _times_power_of_two(dd_add_float(expm1, 1.0), int(k))


@numba.njit
def dd_log(x: DoubleDouble) -> DoubleDouble:
    """Return the natural logarithm of `x`: -infinity at 0, infinity at infinity, NaN below 0.

    ``x = 2^e * y`` with an integer ``e`` and ``y`` in ``[sqrt(1/2), sqrt(2))``, so that
    ``ln(x) = e*ln(2) + 2*atanh(s)`` with ``s = (y - 1)/(y + 1)`` and ``|s| <= 0.172``. ``y - 1`` is exact, so the
    result keeps its relative accuracy next to ``x = 1``, where ``e = 0``.
    """
    if 0.0 < x.hi < math.inf:
        # --- x = 2^e * y ------------------------
        m, e = math.frexp(x.hi)  # m in [1/2, 1)
        if m < _SQRT_HALF:
            e -= 1
        y = DoubleDouble(math.ldexp(x.hi, -e), math.ldexp(x.lo, -e))

        # --- 2*atanh(s) + e*ln(2) ---------------
        s = dd_div(dd_sub_float(y, 1.0), dd_add_float(y, 1.0))
        atanh = dd_mul(evaluate_power_series(_ATANH_SERIES, dd_mul(s, s)), s)
        e_as_float = float(e)
        e_ln2 = dd_add_float(
            dd_add(two_product(e_as_float, _LN2_1), two_product(e_as_float, _LN2_2)), e_as_float * _LN2_3
        )
        return dd_add(DoubleDouble(2.0 * atanh.hi, 2.0 * atanh.lo), e_ln2)
    elif x.hi == 0.0:
        return DoubleDouble(-math.inf, 0.0)
    elif x.hi == math.inf:
        return DoubleDouble(math.inf, 0.0)
    else:
        return DoubleDouble(math.nan, math.nan)


@numba.njit
def dd_power(base: DoubleDouble, exponent: DoubleDouble) -> DoubleDouble:
    """Return ``base^exponent`` for a finite `base` above 0, as ``exp(exponent*ln(base))``.

    The absolute error of ``exponent*ln(base)`` is the relative error of the result, which therefore grows with
    ``L = |exponent*ln(base)|``: for ``L`` above 1, it is up to about ``6*L`` times 2^-106, which is 2^-94 where the
    result comes close to the largest float64.
    """
    return dd_exp(dd_mul(exponent, dd_log(base)))


@numba.njit
def dd_times_exp(factor: DoubleDouble, exponent: DoubleDouble) -> DoubleDouble:
    """Return ``factor*e^exponent``, also where ``e^exponent`` alone overflows or underflows but the product does not.

    The function multiplies twice by the exponential of half the exponent, so `exponent` can be any value up to 1419.

    The result is infinite or NaN where the product overflows. For an `exponent` below about -1343, the exponential of
    half the exponent is below 2^-969, so the ``lo`` part of the result loses digits, even where the result is large.
    """
    exp_of_half_exponent = dd_exp(DoubleDouble(0.5 * exponent.hi, 0.5 * exponent.lo))
    return dd_mul(dd_mul(factor, exp_of_half_exponent), exp_of_half_exponent)


@numba.njit
def dd_sin_pi(x: DoubleDouble) -> DoubleDouble:
    """Return ``sin(pi*x)``, which keeps its relative accuracy next to each zero at an integer; NaN for an infinite x.

    ``x = n + r`` with an integer ``n`` and ``|r| <= 1/2``, both found without rounding, so that
    ``sin(pi*x) = (-1)^n * sin(pi*r)``. The series of ``sin`` at ``pi*|r|`` gives the value for ``|r| <= 1/4``, and the
    series of ``cos`` at ``pi*(1/2 - |r|)`` gives it for ``|r| > 1/4``.
    """
    if not math.isfinite(x.hi):
        return DoubleDouble(math.nan, math.nan)
    else:
        # --- x = n + r, in 2 steps --------------
        # The first step takes n from x.hi. The second takes x.lo's integer contribution, which is nonzero where
        # |x.lo| is above 1/2, or where (x.hi - n) + x.lo exceeds 1/2 in magnitude.
        n_from_hi = _nearest_integer(x.hi)
        r = two_sum(x.hi - n_from_hi, x.lo)
        n_from_lo = _nearest_integer(r.hi)
        r = two_sum(r.hi - n_from_lo, r.lo)
        is_negative = (r.hi < 0.0) != (_is_odd(n_from_hi) != _is_odd(n_from_lo))

        # --- sin(pi*|r|) ------------------------
        if r.hi < 0.0:
            r = DoubleDouble(-r.hi, -r.lo)
        if r.hi <= 0.25:
            t = dd_mul(DD_PI, r)
            value = dd_mul(evaluate_power_series(_SIN_SERIES, dd_mul(t, t)), t)
        else:
            t = dd_mul(DD_PI, dd_sub(_HALF, r))
            value = evaluate_power_series(_COS_SERIES, dd_mul(t, t))

        if is_negative:
            return DoubleDouble(-value.hi, -value.lo)
        else:
            return value


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _times_power_of_two(x: DoubleDouble, k: int) -> DoubleDouble:
    """Return ``x * 2^k`` for ``k`` in ``[-2044, 2046]``, infinite where it overflows, without raising an error.

    The factor is applied in 2 halves, each a normal float64, so that the result is rounded only once, also
    where it is subnormal; `math.ldexp` would raise `OverflowError` in plain Python where the result overflows.
    """
    k_first = k // 2
    first_factor = math.ldexp(1.0, k_first)
    second_factor = math.ldexp(1.0, k - k_first)
    return DoubleDouble(x.hi * first_factor * second_factor, x.lo * first_factor * second_factor)


@numba.njit
def _nearest_integer(v: float) -> float:
    """Return an integer ``n`` with ``|v - n| <= 1/2 + 2^-53``, such that ``v - n`` is exact in float64.

    For ``|v| < 1/2``, ``n`` is 0, because ``v + 1/2`` could round up to 1 and ``v - 1`` would then not be exact.
    """
    if abs(v) < 0.5:
        return 0.0
    elif abs(v) < _TWO_POW_52:
        return float(math.floor(v + 0.5))
    else:
        return v


@numba.njit
def _is_odd(n: float) -> bool:
    """Return whether the integer-valued float64 `n` is odd."""
    if abs(n) >= _TWO_POW_53:
        return False
    else:
        return n - 2.0 * math.floor(0.5 * n) != 0.0
