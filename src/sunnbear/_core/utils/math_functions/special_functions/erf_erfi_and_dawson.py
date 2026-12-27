"""This module holds the Dawson function, the imaginary error function, and the difference of 2 values of each.

It also holds the difference of 2 values of the error function, whose values `math.erf` and `math.erfc` give.

The Dawson function ``D(x)`` is ``exp(-x^2)`` times the integral of ``exp(t^2)`` over ``t`` from 0 to ``x`` (DLMF
7.2.5), and the imaginary error function ``erfi(x)`` is ``2/sqrt(pi)`` times that integral, so that
``erfi(x) = 2/sqrt(pi)*exp(x^2)*D(x)``.

The error function ``erf(x)`` is ``2/sqrt(pi)`` times the integral of ``exp(-t^2)`` over ``t`` from 0 to ``x`` (DLMF
7.2.1). All 3 functions are odd. For ``x > 0``:

- ``D`` rises from 0 to its maximum, 0.5410 at 0.9241, and then decays about as ``1/(2*x)``;
- ``erfi`` grows, about as ``exp(x^2)/(sqrt(pi)*x)`` for a large ``x``;
- ``erf`` rises to 1, and ``1 - erf(x)`` falls about as ``exp(-x^2)/(sqrt(pi)*x)`` for a large ``x``.

`dawson_function` is within 3 ulps of the exact value, and `erfi` within 6 ulps. The 2 functions are computed as
follows:

- **up to 7, `dawson_function`** sums the Taylor series of ``D`` about ``m``, the multiple of 1/2 that is nearest to
  ``|x|``; 2 tables hold ``D(m)`` and ``D'(m)``;
- **above 7, `dawson_function`** sums the asymptotic series of ``D`` (DLMF 7.12.1), whose smallest term there is below
  1e-20;
- **`erfi`** multiplies the Dawson function by ``exp(x^2)``, with ``x^2`` split into its rounded value and its rounding
  error, so that rounding ``x^2`` costs no accuracy.

`dawson_function_difference`, `erf_difference` and `erfi_difference` compute ``F(r + offset) - F(r)``, where ``F`` is
``D``, ``erf`` or ``erfi``, without cancellation next to ``offset = 0``:

- where ``|offset|`` is at most 1/2 and at most ``1/(1 + |r|)``, they sum the Taylor series of the function about ``r``,
  without its constant term;
- elsewhere, they return the difference of the 2 values. `erf_difference` subtracts 2 values of ``1 - erf``, or of
  ``1 + erf`` for a negative ``r``, because ``erf`` rounds to 1 or -1 far from 0.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/7).
"""

import math

import numba

from sunnbear._core.utils.double_double import two_product

# `DAWSON_FUNCTION_VALUES[i]` and `DAWSON_FUNCTION_DERIVATIVES[i]` are the float64 values of D and D' at i/2, computed
# with mpmath. The derivatives have a table of their own, because 1 - 2*x*D(x) cancels as x grows.
DAWSON_FUNCTION_VALUES = (
    0.0,
    0.4244363835020223,
    0.5380795069127684,
    0.4282490710853986,
    0.30134038892379195,
    0.2230837221674355,
    0.1782710306105583,
    0.14962159308075648,
    0.12934800123600512,
    0.11408861022682498,
    0.10213407442427684,
    0.09249323231075476,
    0.08454268897454385,
    0.07786781898606987,
    0.0721809746582363,
)
DAWSON_FUNCTION_DERIVATIVES = (
    1.0,
    0.5755636164979777,
    -0.07615901382553684,
    -0.2847472132561959,
    -0.20536155569516787,
    -0.1154186108371774,
    -0.06962618366334973,
    -0.047351151565295395,
    -0.03478400988804092,
    -0.02679749204142482,
    -0.021340744242768356,
    -0.01742555541830236,
    -0.014512267694526227,
    -0.012281646818908329,
    -0.010533645215308089,
)
_ASYMPTOTIC_SERIES_MIN_X = 7.0
_TWO_OVER_SQRT_PI = 1.1283791670955126
# Beyond this |x|, no function calls `_times_exp_of_plus_or_minus_square`, which can return NaN or an infinity of the
# wrong sign for a far larger |x|:
#
# - `erfi` returns ±infinity. erfi overflows float64 above about 26.71, so between 26.71 and this limit, the computed
#   value itself overflows to infinity.
# - `erf_difference` subtracts 2 values of `math.erfc`, which are 0 where 1 - |erf| underflows float64.
_EXP_OF_SQUARE_MAX_ABS_X = 27.0

# The Taylor series about r is summed for |offset| up to this value. Without this limit, the other condition of
# `_is_within_taylor_series_range` would let |offset| reach 1 at r = 0, where the series needs more terms.
_SERIES_MAX_OFFSET = 0.5
# Each Taylor series stops once its last `_SERIES_N_SMALL_TERMS` terms are each below `_SERIES_TOLERANCE` times the sum:
# each term depends on the 2 before it, and at r = 0 every other term is 0, so 1 small term does not show that the sum
# has converged.
#
# The asymptotic series stops at the first small term, because its terms are positive and shrink up to that term.
_SERIES_N_SMALL_TERMS = 2
_SERIES_TOLERANCE = 2.0**-60


@numba.njit
def dawson_function(x: float) -> float:
    """Return the Dawson function ``D(x)``, within 3 ulps: 0 at ±infinity, NaN for NaN."""
    return _dawson_function_and_derivative(x)[0]


@numba.njit
def dawson_function_difference(offset: float, r: float) -> float:
    """Return ``D(r + offset) - D(r)`` without cancellation next to ``r``; NaN where ``r`` or ``offset`` is NaN.

    The difference keeps its relative accuracy also on the slow decay at a large ``|r|``, but not for ``r`` next to an
    extremum of ``D``, at ±0.9241, where ``D'(r)`` is close to 0.
    """
    if _is_within_taylor_series_range(offset, r):
        d_at_r, derivative_at_r = _dawson_function_and_derivative(r)
        return _dawson_function_difference_by_taylor_series(offset, r, d_at_r, derivative_at_r)
    else:
        return dawson_function(r + offset) - dawson_function(r)


@numba.njit
def erfi(x: float) -> float:
    """Return the imaginary error function ``erfi(x)``, within 6 ulps: NaN for NaN.

    Where ``|x|`` is above about 26.71, ``erfi`` overflows float64, and the result is ±infinity.
    """
    if abs(x) > _EXP_OF_SQUARE_MAX_ABS_X:
        return math.copysign(math.inf, x)
    else:
        return _times_exp_of_plus_or_minus_square(_TWO_OVER_SQRT_PI * dawson_function(x), x, exponent_sign=1.0)


@numba.njit
def erfi_difference(offset: float, r: float) -> float:
    """Return ``erfi(r + offset) - erfi(r)`` without cancellation next to ``offset = 0``.

    Where 1 or both of the 2 values overflow float64, the result can be finite, infinite or NaN. It is NaN where ``r``
    or ``offset`` is NaN.
    """
    if _is_within_taylor_series_range(offset, r) and abs(r) <= _EXP_OF_SQUARE_MAX_ABS_X:
        return _erf_or_erfi_difference_by_taylor_series(offset, r, exponent_sign=1.0)
    else:
        return erfi(r + offset) - erfi(r)


@numba.njit
def erf_difference(offset: float, r: float) -> float:
    """Return ``erf(r + offset) - erf(r)`` without cancellation next to ``offset = 0``.

    The difference keeps its relative accuracy also far from 0, where ``erf`` is close to 1 or -1. Beyond ``|r|`` of
    about 26, ``1 - |erf(r)|`` underflows float64, and so does the difference next to ``offset = 0``.

    The result is NaN where ``r`` or ``r + offset`` is NaN.
    """
    if _is_within_taylor_series_range(offset, r) and abs(r) <= _EXP_OF_SQUARE_MAX_ABS_X:
        return _erf_or_erfi_difference_by_taylor_series(offset, r, exponent_sign=-1.0)
    elif r >= 0.0:
        return math.erfc(r) - math.erfc(r + offset)
    else:
        return math.erfc(-(r + offset)) - math.erfc(-r)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _is_within_taylor_series_range(offset: float, r: float) -> bool:
    """Return whether the Taylor series about ``r`` gives the difference at `offset`; False where either is NaN.

    Within this range, ``x^2`` changes by at most 2 between ``r`` and ``r + offset``, which keeps the terms of the
    series of ``D``, ``erf`` and ``erfi`` small, so that summing them loses little accuracy.
    """
    return abs(offset) <= _SERIES_MAX_OFFSET and abs(offset) * (1.0 + abs(r)) <= 1.0


@numba.njit
def _dawson_function_and_derivative(x: float) -> tuple[float, float]:
    """Return ``D(x)`` and its derivative ``D'(x) = 1 - 2*x*D(x)``.

    For ``|x| > 7``, the derivative keeps its relative accuracy, although ``2*x*D(x)`` is close to 1 there. For
    ``|x| <= 7``, it is computed as ``1 - 2*x*D(x)``, which loses up to 2 digits toward 7, and more next to ±0.9241,
    where ``D'`` is 0.
    """
    abs_x = abs(x)
    if math.isnan(x):
        return x, x
    elif abs_x <= _ASYMPTOTIC_SERIES_MIN_X:
        i = math.floor(2.0 * abs_x + 0.5)
        m = 0.5 * i
        d_at_m = DAWSON_FUNCTION_VALUES[i]
        derivative_at_m = DAWSON_FUNCTION_DERIVATIVES[i]
        d = d_at_m + _dawson_function_difference_by_taylor_series(abs_x - m, m, d_at_m, derivative_at_m)
        return math.copysign(d, x), 1.0 - 2.0 * abs_x * d
    else:
        # The asymptotic series is D(x) = (1 + s)/(2*x), with s the sum over k >= 1 of 1*3*...*(2*k - 1)/(2*x^2)^k, so
        # the derivative 1 - 2*x*D(x) is -s, without cancellation.
        inverse = 1.0 / abs_x
        z = 0.5 * inverse * inverse
        term = z
        s = z
        k = 1
        while term > _SERIES_TOLERANCE * s:
            k += 1
            term *= (2 * k - 1) * z
            s += term
        return math.copysign(0.5 * inverse * (1.0 + s), x), -s


@numba.njit
def _dawson_function_difference_by_taylor_series(
    offset: float, r: float, d_at_r: float, derivative_at_r: float
) -> float:
    """Return ``D(r + offset) - D(r)`` as the Taylor series of ``D`` about ``r``, without its constant term.

    The caller passes ``d_at_r = D(r)`` and ``derivative_at_r = D'(r)``. The terms ``a_k`` of the series at ``offset``
    start with ``a_0 = D(r)`` and ``a_1 = D'(r)*offset``. ``D' = 1 - 2*x*D`` then gives the recurrence ``a_(k+1) =
    -2*(r*offset*a_k + offset^2*a_(k-1))/(k + 1)``.

    The loop does not end for NaN, so the caller rules NaN out first.
    """
    r_times_offset = r * offset
    offset_squared = offset * offset
    term_previous = d_at_r
    term = derivative_at_r * offset
    total = term
    n_small_terms = 0
    k = 1
    while n_small_terms < _SERIES_N_SMALL_TERMS:
        k += 1
        # compute a_k from a_(k-1) and a_(k-2)
        term_previous, term = term, -2.0 * (r_times_offset * term + offset_squared * term_previous) / k
        total += term
        if abs(term) <= _SERIES_TOLERANCE * abs(total):
            n_small_terms += 1
        else:
            n_small_terms = 0
    return total


@numba.njit
def _erf_or_erfi_difference_by_taylor_series(offset: float, r: float, exponent_sign: float) -> float:
    """Return ``F(r + offset) - F(r)``, by integrating the Taylor series of the derivative of ``F``.

    With ``s`` the `exponent_sign`, ``F`` is ``erfi`` for ``s = 1``, and ``erf`` for ``s = -1``. Its derivative at
    ``r + t`` is ``2/sqrt(pi)*exp(s*r^2)*g(t)``, with ``g(t) = exp(s*(2*r*t + t^2))``.

    The terms ``b_k`` of the Taylor series of ``g`` at ``t = offset`` start with ``b_0 = 1``, and ``g' = 2*s*(r + t)*g``
    gives the recurrence ``b_(k+1) = 2*s*(r*offset*b_k + offset^2*b_(k-1))/(k + 1)``.

    The integral of ``g`` from 0 to ``offset`` is ``offset*(sum over k >= 0 of b_k/(k + 1))``.

    The loop does not end for NaN, so the caller rules NaN out first.
    """
    r_times_offset = r * offset
    offset_squared = offset * offset
    b_previous = 0.0
    b = 1.0
    total = 1.0
    n_small_terms = 0
    k = 0
    while n_small_terms < _SERIES_N_SMALL_TERMS:
        k += 1
        # compute b_k from b_(k-1) and b_(k-2)
        b_previous, b = b, 2.0 * exponent_sign * (r_times_offset * b + offset_squared * b_previous) / k
        term = b / (k + 1)
        total += term
        if abs(term) <= _SERIES_TOLERANCE * abs(total):
            n_small_terms += 1
        else:
            n_small_terms = 0
    return _times_exp_of_plus_or_minus_square(_TWO_OVER_SQRT_PI * offset * total, r, exponent_sign)


@numba.njit
def _times_exp_of_plus_or_minus_square(factor: float, x: float, exponent_sign: float) -> float:
    """Return ``factor*exp(s*x^2)`` for an ``exponent_sign`` ``s`` of 1 or -1, without rounding ``x^2``.

    The function holds for ``|x|`` up to `_EXP_OF_SQUARE_MAX_ABS_X`.

    Near ``x = 26``, rounding ``x^2`` would by itself move ``exp(x^2)`` by up to several hundred ulps.

    With ``x^2 = hi + lo`` exactly, ``exp(s*x^2)`` is ``exp(s*hi)*(1 + s*lo)`` to float64 accuracy. The function
    multiplies by ``exp(s*hi/2)`` twice, so that the result is finite wherever ``factor*exp(s*x^2)`` is, also where
    ``exp(x^2)`` overflows.
    """
    x_squared = two_product(x, x)
    exp_of_half_exponent = math.exp(0.5 * exponent_sign * x_squared.hi)
    return factor * exp_of_half_exponent * (1.0 + exponent_sign * x_squared.lo) * exp_of_half_exponent
