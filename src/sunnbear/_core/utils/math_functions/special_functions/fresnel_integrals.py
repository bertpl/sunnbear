"""This module holds the Fresnel integrals ``C`` and ``S``, and the difference of 2 values of each.

``C(x)`` is the integral of ``cos(pi*t^2/2)`` over ``t`` from 0 to ``x``, and ``S(x)`` that of ``sin(pi*t^2/2)`` (DLMF
7.2.7 and 7.2.8).

Both functions are odd. For ``x > 0`` they rise from 0 to a first maximum, at 1 for ``C`` and at ``sqrt(2)`` for ``S``,
and then oscillate about 1/2, with ripples that shrink as ``x`` grows: their height is about ``1/(pi*x)``, and their
width about ``1/x``.

`fresnel_integral_c` and `fresnel_integral_s` are within 5 ulps. They compute their value in 1 of these ways, depending
on ``|x|``:

- **below 1.6:** the Cephes Math Library's rational approximations ``x*P(x^4)/Q(x^4)`` for ``C`` and
  ``x^3*P(x^4)/Q(x^4)`` for ``S``;
- **above:** ``C(x) = 1/2 + (f*sin(p) - g*cos(p))/(pi*x)`` and ``S(x) = 1/2 - (f*cos(p) + g*sin(p))/(pi*x)``, where
  ``p = pi*x^2/2`` is the phase of the ripples, and ``f`` and ``g`` are 2 functions of ``x`` that do not oscillate,
  computed with Cephes's rational approximations. The module reduces ``x^2/2`` modulo 2 without rounding, so that the
  phase keeps its accuracy for a large ``x``;
- **where ``|x|`` is so large that every float64 is an even integer:** ±1/2 instead, which is within 1 ulp of both
  functions.

`fresnel_integral_c_difference` and `fresnel_integral_s_difference` compute ``F(r + offset) - F(r)`` without
cancellation next to ``offset = 0``:

- where ``|offset|`` is at most 1/2 and at most ``1/(1 + |r|)``, they sum the Taylor series of the function about ``r``,
  without its constant term;
- elsewhere, they return the difference of the 2 values.

Sources: the function ``fresnl`` of the Cephes Math Library, in SciPy's translation into C++; the formulas of the NIST
Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/7).
"""

# The rational approximations of this module are ported from C++ code under the BSD 3-Clause license, © 2024 SciPy,
# itself translated from the Cephes Math Library, © Stephen L. Moshier; THIRD_PARTY_NOTICES.md holds that code's
# copyright and license notice.

import math

import numba
import numpy as np

from sunnbear._core.utils.double_double import two_product, two_sum

from .polynomials import evaluate_monic_polynomial, evaluate_polynomial

_C_AND_S_APPROXIMATION_MAX_X = 1.6
# From 2^53 on, a float64 x is an even integer, so x^2/2 is an even integer too, and C and S are within 1 ulp
# of 1/2.
_MIN_X_WHERE_FLOATS_ARE_EVEN_INTEGERS = 2.0**53

# The Taylor series about r is summed for |offset| up to this value. Without this limit, the other condition of
# `_is_within_taylor_series_range` would let |offset| reach 1 at r = 0, where the series needs more terms.
_SERIES_MAX_OFFSET = 0.5
# The series stops once its last `_SERIES_N_SMALL_TERMS` terms are each below `_SERIES_TOLERANCE` times the sum. At
# r = 0, 3 of each 4 consecutive terms of a sum are 0, so 3 small terms in a row do not show that the sum has converged.
_SERIES_N_SMALL_TERMS = 4
_SERIES_TOLERANCE = 2.0**-60

# fmt: off
# The coefficient tuples hold each polynomial's coefficients from the highest power down. A tuple marked `monic` goes
# to `evaluate_monic_polynomial`, which evaluates a polynomial whose leading coefficient is 1, so the tuple omits that
# coefficient.
_S_NUMERATOR = (
    -2.99181919401019853726e3, 7.08840045257738576863e5, -6.29741486205862506537e7, 2.54890880573376359104e9,
    -4.42979518059697779103e10, 3.18016297876567817986e11,
)
_S_DENOMINATOR = (  # monic
    2.81376268889994315696e2, 4.55847810806532581675e4, 5.17343888770096400730e6, 4.19320245898111231129e8,
    2.24411795645340920940e10, 6.07366389490084639049e11,
)
_C_NUMERATOR = (
    -4.98843114573573548651e-8, 9.50428062829859605134e-6, -6.45191435683965050962e-4, 1.88843319396703850064e-2,
    -2.05525900955013891793e-1, 9.99999999999999998822e-1,
)
_C_DENOMINATOR = (
    3.99982968972495980367e-12, 9.15439215774657478799e-10, 1.25001862479598821474e-7, 1.22262789024179030997e-5,
    8.68029542941784300606e-4, 4.12142090722199792936e-2, 1.00000000000000000118e0,
)
_F_NUMERATOR = (
    4.21543555043677546506e-1, 1.43407919780758885261e-1, 1.15220955073585758835e-2, 3.45017939782574027900e-4,
    4.63613749287867322088e-6, 3.05568983790257605827e-8, 1.02304514164907233465e-10, 1.72010743268161828879e-13,
    1.34283276233062758925e-16, 3.76329711269987889006e-20,
)
_F_DENOMINATOR = (  # monic
    7.51586398353378947175e-1, 1.16888925859191382142e-1, 6.44051526508858611005e-3, 1.55934409164153020873e-4,
    1.84627567348930545870e-6, 1.12699224763999035261e-8, 3.60140029589371370404e-11, 5.88754533621578410010e-14,
    4.52001434074129701496e-17, 1.25443237090011264384e-20,
)
_G_NUMERATOR = (
    5.04442073643383265887e-1, 1.97102833525523411709e-1, 1.87648584092575249293e-2, 6.84079380915393090172e-4,
    1.15138826111884280931e-5, 9.82852443688422223854e-8, 4.45344415861750144738e-10, 1.08268041139020870318e-12,
    1.37555460633261799868e-15, 8.36354435630677421531e-19, 1.86958710162783235106e-22,
)
_G_DENOMINATOR = (  # monic
    1.47495759925128324529e0, 3.37748989120019970451e-1, 2.53603741420338795122e-2, 8.14679107184306179049e-4,
    1.27545075667729118702e-5, 1.04314589657571990585e-7, 4.60680728146520428211e-10, 1.10273215066240270757e-12,
    1.38796531259578871258e-15, 8.39158816283118707363e-19, 1.86958710162783236342e-22,
)
# fmt: on


@numba.njit
def fresnel_integral_c(x: float) -> float:
    """Return the Fresnel integral ``C(x)``, within 5 ulps; the value is ±1/2 at ±infinity, and NaN for NaN."""
    return _fresnel_integrals(x)[0]


@numba.njit
def fresnel_integral_s(x: float) -> float:
    """Return the Fresnel integral ``S(x)``, within 5 ulps; the value is ±1/2 at ±infinity, and NaN for NaN."""
    return _fresnel_integrals(x)[1]


@numba.njit
def fresnel_integral_c_difference(offset: float, r: float) -> float:
    """Return ``C(r + offset) - C(r)`` without cancellation next to ``r``; NaN where ``r`` or ``offset`` is NaN."""
    return _fresnel_integral_differences(offset, r)[0]


@numba.njit
def fresnel_integral_s_difference(offset: float, r: float) -> float:
    """Return ``S(r + offset) - S(r)`` without cancellation next to ``r``; NaN where ``r`` or ``offset`` is NaN.

    The difference does not cancel for ``r`` at or next to 0 either, where ``S`` has a triple zero.
    """
    return _fresnel_integral_differences(offset, r)[1]


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _fresnel_integrals(x: float) -> tuple[float, float]:
    """Return ``C(x)`` and ``S(x)``."""
    abs_x = abs(x)
    if math.isnan(x):
        return x, x
    elif abs_x < _C_AND_S_APPROXIMATION_MAX_X:
        x_squared = x * x
        x_to_4 = x_squared * x_squared
        c = x * evaluate_polynomial(x_to_4, _C_NUMERATOR) / evaluate_polynomial(x_to_4, _C_DENOMINATOR)
        s_over_x_cubed = evaluate_polynomial(x_to_4, _S_NUMERATOR) / evaluate_monic_polynomial(x_to_4, _S_DENOMINATOR)
        return c, x * x_squared * s_over_x_cubed
    elif abs_x < _MIN_X_WHERE_FLOATS_ARE_EVEN_INTEGERS:
        # --- f and g of the module docstring ----
        inverse_pi_x_squared = 1.0 / (math.pi * (abs_x * abs_x))
        w = inverse_pi_x_squared * inverse_pi_x_squared
        f = 1.0 - w * evaluate_polynomial(w, _F_NUMERATOR) / evaluate_monic_polynomial(w, _F_DENOMINATOR)
        g = inverse_pi_x_squared * evaluate_polynomial(w, _G_NUMERATOR) / evaluate_monic_polynomial(w, _G_DENOMINATOR)
        # --- the ripples about 1/2 --------------
        cosine, sine = _cos_and_sin_of_half_pi_x_squared(abs_x)
        c = 0.5 + (f * sine - g * cosine) / (math.pi * abs_x)
        s = 0.5 - (f * cosine + g * sine) / (math.pi * abs_x)
        return math.copysign(c, x), math.copysign(s, x)
    else:
        return math.copysign(0.5, x), math.copysign(0.5, x)


@numba.njit
def _fresnel_integral_differences(offset: float, r: float) -> tuple[float, float]:
    """Return ``C(r + offset) - C(r)`` and ``S(r + offset) - S(r)`` without cancellation next to ``offset = 0``."""
    if _is_within_taylor_series_range(offset, r):
        return _fresnel_integral_differences_by_taylor_series(offset, r)
    else:
        c_at_sum, s_at_sum = _fresnel_integrals(r + offset)
        c_at_r, s_at_r = _fresnel_integrals(r)
        return c_at_sum - c_at_r, s_at_sum - s_at_r


@numba.njit
def _cos_and_sin_of_half_pi_x_squared(x: float) -> tuple[float, float]:
    """Return ``cos(pi*x^2/2)`` and ``sin(pi*x^2/2)``, the derivatives of ``C`` and ``S``, for a finite ``x``.

    Both keep their relative accuracy next to their zeros, because the function reduces ``x^2/2`` to its distance from
    the nearest multiple of 1/2 without rounding error, before it multiplies by ``pi``. `dd_sin_pi` would give the same
    values, but it computes them to double-double accuracy, which takes over 20 times longer.
    """
    if abs(x) >= _MIN_X_WHERE_FLOATS_ARE_EVEN_INTEGERS:
        return 1.0, 0.0
    else:
        # --- x^2/2 modulo 2 ---------------------
        x_squared = two_product(x, x)
        hi = np.fmod(0.5 * x_squared.hi, 2.0)
        lo = np.fmod(0.5 * x_squared.lo, 2.0)
        # --- minus the nearest multiple of 1/2 --
        n_quarter_turns = math.floor(2.0 * (hi + lo) + 0.5)
        hi_minus_multiple = two_sum(hi, -0.5 * n_quarter_turns)
        remainder = two_sum(hi_minus_multiple.hi, lo)
        angle = math.pi * (remainder.hi + (remainder.lo + hi_minus_multiple.lo))
        cosine = math.cos(angle)
        sine = math.sin(angle)
        # --- the quarter turns ------------------
        if n_quarter_turns % 2 == 1:
            cosine, sine = -sine, cosine
        if n_quarter_turns % 4 >= 2:
            cosine, sine = -cosine, -sine
        return cosine, sine


@numba.njit
def _is_within_taylor_series_range(offset: float, r: float) -> bool:
    """Return whether `_fresnel_integral_differences_by_taylor_series` applies; False where ``r`` or ``offset`` is NaN.

    The condition ``|offset|*(1 + |r|) <= 1`` limits the change of the phase ``pi*x^2/2`` between ``r`` and ``r +
    offset`` to at most ``pi``, which keeps the terms of the series small, so that summing them loses little accuracy.
    """
    return abs(offset) <= _SERIES_MAX_OFFSET and abs(offset) * (1.0 + abs(r)) <= 1.0


@numba.njit
def _fresnel_integral_differences_by_taylor_series(offset: float, r: float) -> tuple[float, float]:
    """Return ``C(r + offset) - C(r)`` and ``S(r + offset) - S(r)``, from the Taylor series of the 2 derivatives.

    `_fresnel_integral_differences` calls this function only where `_is_within_taylor_series_range` holds: outside that
    range the sum can lose accuracy, and for NaN the loop does not end.

    Let ``c_k`` and ``s_k`` be the terms in ``t^k`` of the Taylor series of ``cos(pi*(r + t)^2/2)`` and ``sin(pi*(r +
    t)^2/2)`` about ``t = 0``, evaluated at ``t = offset``. The 2 differences are then ``offset*(sum over k >= 0 of
    c_k/(k + 1))`` and ``offset*(sum over k >= 0 of s_k/(k + 1))``. The derivatives of the cosine and the sine give

        c_(k+1) = -pi*(r*offset*s_k + offset^2*s_(k-1))/(k + 1)
        s_(k+1) = pi*(r*offset*c_k + offset^2*c_(k-1))/(k + 1)

    with ``c_(-1) = s_(-1) = 0``.
    """
    r_times_offset = r * offset
    offset_squared = offset * offset
    cos_term_previous, sin_term_previous = 0.0, 0.0
    cos_term, sin_term = _cos_and_sin_of_half_pi_x_squared(r)
    c_sum, s_sum = cos_term, sin_term
    n_small_terms = 0
    k = 0
    while n_small_terms < _SERIES_N_SMALL_TERMS:
        k += 1
        # --- c_k and s_k of the docstring -------
        cos_term_next = -math.pi * (r_times_offset * sin_term + offset_squared * sin_term_previous) / k
        sin_term_next = math.pi * (r_times_offset * cos_term + offset_squared * cos_term_previous) / k
        cos_term_previous, sin_term_previous, cos_term, sin_term = cos_term, sin_term, cos_term_next, sin_term_next
        # --- the terms of the 2 sums ------------
        c_term = cos_term / (k + 1)
        s_term = sin_term / (k + 1)
        c_sum += c_term
        s_sum += s_term
        if abs(c_term) <= _SERIES_TOLERANCE * abs(c_sum) and abs(s_term) <= _SERIES_TOLERANCE * abs(s_sum):
            n_small_terms += 1
        else:
            n_small_terms = 0
    return offset * c_sum, offset * s_sum
