"""This module holds the Bessel function of the 2nd kind of real order, ``Y_nu(x)``, and its zeros.

`bessel_yv` computes ``Y_nu(x)`` in 1 of 3 regimes, depending on ``x``:

- **Temme's series,** for ``x < 0.75``, next to the pole at ``x = 0``: the series gives ``Y`` at 2 orders between -1/2
  and 3/2, and the forward recurrence of DLMF 10.6.1 computes ``Y_nu`` from these 2 values. No ``Y_nu`` has a zero below
  0.75;
- **Hankel's expansion,** from `hankel_min_x` on;
- **Steed's method,** in between: Miller's recurrence and a continued fraction give ``Y`` at 2 orders from 0 to 2, and
  the forward recurrence computes ``Y_nu`` from these 2 values. Double-double arithmetic keeps the relative accuracy
  next to a zero, where the terms of the recurrence nearly cancel.

`bessel_yv` takes 0.1 to 1.5 microseconds per value from Temme's series and Hankel's expansion, and 3 to 65 from
Steed's method, whose continued fraction needs more steps as ``x`` falls.

`bessel_yv_zero` finds a zero by Newton's method on the phase of ``J_nu + i*Y_nu``, which always increases with ``x``.

Sources:

- Boost.Math's ``bessel_jy.hpp``, for Temme's series and the continued fraction;
- the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/10).

References:
    - Temme, N. M. (1976). On the Numerical Evaluation of the Ordinary Bessel Function of the Second Kind. Journal of
      Computational Physics, 21(3), 343-350. https://doi.org/10.1016/0021-9991(76)90032-2
"""
# Temme's series in `_bessel_yv_and_yv_of_next_order_by_temme_series` and the continued fraction in
# `_steed_continued_fraction` are ported from C++ code under the Boost Software License 1.0, Copyright (c) 2006 Xiaogang
# Zhang; THIRD_PARTY_NOTICES.md holds that code's copyright and license notice.

import math

import numba

from sunnbear._core.utils.double_double import (
    ComplexDoubleDouble,
    DoubleDouble,
    cdd_mul,
    cdd_reciprocal,
    dd_add,
    dd_add_float,
    dd_div,
    dd_div_float,
    dd_mul,
    dd_sub,
    two_product,
    two_sum,
)

from .argument_limits import LARGEST_ORDER, LARGEST_X
from .first_kind import bessel_jv
from .hankel_expansion import bessel_by_hankel_expansion, hankel_min_x
from .miller_recurrence import miller_recurrence_values, normalize_miller_value

# Below `_TEMME_MAX_X`, Temme's series converges fast, and the continued fraction of Steed's method slowly.
_TEMME_MAX_X = 0.75
# These are the Taylor coefficients of 1/Gamma(1 + v) about v = 0 (DLMF 5.7.1), as mpmath computed them at 40 digits:
# those of the even and of the odd powers, each highest power first. For |v| <= 1/2, the terms left out are below 1e-23
# of the sum.
_RECIPROCAL_GAMMA_OF_1_PLUS_V_EVEN_COEFFICIENTS = (
    1.2267786282382608e-15,
    -2.0583260535665068e-14,
    -3.6968056186422057e-12,
    1.0434267116911005e-10,
    5.0020076444692229e-09,
    -2.0563384169776071e-07,
    -1.2504934821426707e-06,
    0.00012805028238811619,
    -0.0011651675918590651,
    -0.0096219715278769736,
    0.1665386113822914895,
    -0.65587807152025388,
    1.0,
)
_RECIPROCAL_GAMMA_OF_1_PLUS_V_ODD_COEFFICIENTS = (
    -1.1812593016974588e-16,
    -5.3481225394230180e-15,
    5.1003702874544760e-13,
    7.7822634399050713e-12,
    -1.1812745704870201e-09,
    6.1160951044814158e-09,
    1.1330272319816959e-06,
    -2.0134854780788239e-05,
    -0.00021524167411495097,
    0.0072189432466630995,
    -0.042197734555544337,
    -0.042002635034095236,
    0.57721566490153286,
)
# Newton's method on the phase stops at a relative step below `_RELATIVE_NEWTON_STEP_TOLERANCE`. It converges
# quadratically, so the error after that step is below float64 accuracy.
_RELATIVE_NEWTON_STEP_TOLERANCE = 1e-10


@numba.njit
def bessel_yv(nu: float, x: float) -> float:
    """Return ``Y_nu(x)`` for a real order ``nu`` from 0 to 20 and ``x > 0``, within 8 ulps, also next to its zeros.

    Closer to a zero than a relative distance of 1e-12, the absolute error stays below 1e-25, and the sign is right.

    At ``x = 0``, and next to 0 where ``Y_nu(x)`` overflows, the function returns minus infinity. It returns NaN for a
    negative ``x``, for an order outside ``[0, 20]``, for ``x`` above 1e12, where its accuracy is not verified, and
    for NaN.
    """
    if not (0.0 <= nu <= LARGEST_ORDER and 0.0 <= x <= LARGEST_X):
        return math.nan
    elif x == 0.0:
        return -math.inf
    elif x < _TEMME_MAX_X:
        return _bessel_yv_by_temme_series(nu, x)
    elif x < hankel_min_x(nu):
        return _bessel_yv_by_steed_method(nu, x)
    else:
        return bessel_by_hankel_expansion(nu, x, is_second_kind=True)


@numba.njit
def bessel_yv_zero(nu: float, m: float) -> float:
    """Return the `m`-th positive zero of ``Y_nu``, for a real order ``nu`` from 0 to 20 and an integer ``m >= 1``.

    The result is within 2 ulps of the zero. It is NaN for an order outside ``[0, 20]``, and for a zero above 1e12.

    With ``J_nu + i*Y_nu = M*exp(i*theta)``, the phase ``theta(x)`` grows from ``-pi/2`` at ``x = 0``, and ``Y_nu`` has
    its `m`-th zero at ``theta = (m - 1)*pi``. The function:

    - starts at the ``x`` where the leading term of the phase for a large order (DLMF 10.19.6),
      ``sqrt(x^2 - nu^2) - nu*acos(nu/x) - pi/4``, equals ``(m - 1)*pi``; that term is close to the phase for a small
      order too;
    - refines the start by Newton's method on ``theta``, whose derivative is ``2/(pi*x*M^2)`` (DLMF 10.18.8).
    """
    if not 0.0 <= nu <= LARGEST_ORDER:
        return math.nan
    x = _approximate_bessel_yv_zero(nu, m)
    while True:
        j, y = bessel_jv(nu, x), bessel_yv(nu, x)
        # the phase at x differs by less than pi/2 from the phase at the zero, so atan gives the whole difference
        step = math.atan(y / j) * 0.5 * math.pi * x * (j * j + y * y)
        x -= step
        # the negated comparison also ends the loop at NaN
        if not abs(step) > _RELATIVE_NEWTON_STEP_TOLERANCE * x:
            return x


# ==================================================================================================
#  Helpers: the start of the search for a zero
# ==================================================================================================
@numba.njit
def _approximate_bessel_yv_zero(nu: float, m: float) -> float:
    """Return the solution ``x`` of ``sqrt(x^2 - nu^2) - nu*acos(nu/x) = (m - 3/4)*pi``, close to the `m`-th zero.

    The left side is convex and increases, and Newton's method starts right of the solution, so its steps go down to
    the solution without overshooting it.
    """
    phase = (m - 0.75) * math.pi
    x = phase + 0.5 * math.pi * nu
    while True:
        square_root = math.sqrt(x * x - nu * nu)
        step = (square_root - nu * math.acos(nu / x) - phase) * x / square_root
        x -= step
        # for a small m, the zero of Y_nu lies 0.01 to 0.1 from the exact solution, so a more accurate solution gives no
        # better start
        if not step > 1e-3:
            return x


# ==================================================================================================
#  Helpers: the forward recurrence
# ==================================================================================================
@numba.njit
def _forward_recurrence_of_bessel_yv(
    v: float, x: float, n_steps: int, y: DoubleDouble, y_next: DoubleDouble
) -> DoubleDouble:
    """Return ``Y_(v+n)(x)`` for ``n = n_steps``, from ``y = Y_v(x)`` and ``y_next = Y_(v+1)(x)``.

    The recurrence ``Y_(v+k+1) = 2*(v + k)/x*Y_(v+k) - Y_(v+k-1)`` (DLMF 10.6.1) runs in double-double.
    """
    two_over_x = dd_div_float(DoubleDouble(2.0, 0.0), x)
    for k in range(1, n_steps + 1):
        coefficient = dd_mul(two_sum(v, float(k)), two_over_x)
        y, y_next = y_next, dd_sub(dd_mul(coefficient, y_next), y)
    return y


# ==================================================================================================
#  Helpers: Temme's series
# ==================================================================================================
@numba.njit
def _bessel_yv_by_temme_series(nu: float, x: float) -> float:
    """Return ``Y_nu(x)`` for ``0 < x < _TEMME_MAX_X``, from Temme's series at the 2 orders next to 0.

    ``Y`` grows with the order for these ``x``, so the forward recurrence to ``nu`` loses no accuracy.
    """
    n = math.floor(nu + 0.5)
    v = nu - n
    y, y_next = _bessel_yv_and_yv_of_next_order_by_temme_series(v, x)
    y_nu = _forward_recurrence_of_bessel_yv(v, x, n, DoubleDouble(y, 0.0), DoubleDouble(y_next, 0.0)).hi
    if math.isfinite(y_nu):
        return y_nu
    else:
        # an overflow in the recurrence gives an infinity or NaN
        return -math.inf


@numba.njit
def _bessel_yv_and_yv_of_next_order_by_temme_series(v: float, x: float) -> tuple[float, float]:
    """Return ``Y_v(x)`` and ``Y_(v+1)(x)`` for ``|v| <= 1/2``, by Temme's series.

    The function ports Boost.Math's function ``temme_jy`` of ``bessel_jy.hpp``, and keeps its variable names, which are
    those of Temme's article.

    The results are ``Y_v = -sum over k >= 0 of c_k*g_k`` and ``Y_(v+1) = -(2/x)*sum over k >= 0 of c_k*h_k``, with
    ``c_k = (-x^2/4)^k/k!``. The loop computes ``g_k`` and ``h_k`` from ``f``, ``p`` and ``q``, which follow from their
    values at ``k - 1``.

    The function computes ``g1 = (1/Gamma(1 - v) - 1/Gamma(1 + v))/(2*v)`` and
    ``g2 = (1/Gamma(1 - v) + 1/Gamma(1 + v))/2`` from the Taylor series of ``1/Gamma(1 + v)``, so that the difference in
    ``g1`` loses no accuracy for a small ``v``.
    """
    # --- the terms with the gamma function ------
    v_squared = v * v
    g1 = 0.0
    for coefficient in _RECIPROCAL_GAMMA_OF_1_PLUS_V_ODD_COEFFICIENTS:
        g1 = g1 * v_squared - coefficient
    g2 = 0.0
    for coefficient in _RECIPROCAL_GAMMA_OF_1_PLUS_V_EVEN_COEFFICIENTS:
        g2 = g2 * v_squared + coefficient
    # --- the first terms of the 2 sums ----------
    a = math.log(0.5 * x)
    sigma = -a * v
    if sigma == 0.0:
        d = 1.0
    else:
        d = math.sinh(sigma) / sigma
    if v == 0.0:
        e = 0.0
        vspv = 1.0 / math.pi
    else:
        e = 2.0 * math.sin(0.5 * math.pi * v) ** 2 / v
        vspv = v / math.sin(math.pi * v)
    half_x_power = math.pow(0.5 * x, v)
    p = vspv * (g2 + v * g1) / half_x_power
    q = vspv * (g2 - v * g1) * half_x_power
    f = (g1 * math.cosh(sigma) - g2 * a * d) * 2.0 * vspv
    g = f + e * q
    h = p
    # --- the 2 sums -----------------------------
    factor = 1.0
    total = g
    total_next = h
    k = 1.0
    while abs(factor * g) > 1e-17 * abs(total) or abs(factor * h) > 1e-17 * abs(total_next):
        f = (k * f + p + q) / (k * k - v_squared)
        p /= k - v
        q /= k + v
        g = f + e * q
        h = p - k * g
        factor *= -0.25 * x * x / k
        total += factor * g
        total_next += factor * h
        k += 1.0
    return -total, -2.0 * total_next / x


# ==================================================================================================
#  Helpers: Steed's method
# ==================================================================================================
@numba.njit
def _bessel_yv_by_steed_method(nu: float, x: float) -> float:
    """Return ``Y_nu(x)`` for ``_TEMME_MAX_X <= x < hankel_min_x(nu)``, by Steed's method in double-double.

    With ``n`` the integer part of ``nu`` and ``v = nu - n``:

    - Miller's recurrence gives values proportional to ``J_v`` and ``J_(v+1)``;
    - ``J_v' = v/x*J_v - J_(v+1)`` (DLMF 10.6.2);
    - the continued fraction gives ``p + i*q = (J_v' + i*Y_v')/(J_v + i*Y_v)``, so ``Y_v = (p*J_v - J_v')/q`` and
      ``Y_v' = q*J_v + p*Y_v``;
    - ``Y_(v+1) = v/x*Y_v - Y_v'``, and the forward recurrence leads to ``Y_nu``.

    The normalization of Miller's recurrence is a common factor of all these values, so the function applies it last,
    and ``Y_nu`` keeps its relative accuracy next to a zero.
    """
    n = math.floor(nu)
    v = nu - n
    # --- J_v and J_v', up to a common factor ----
    f_hi, f_lo, s, factor = miller_recurrence_values(v, x, needed_order=0)
    j = DoubleDouble(f_hi[0], f_lo[0])
    v_over_x = dd_div_float(DoubleDouble(v, 0.0), x)
    j_derivative = dd_sub(dd_mul(v_over_x, j), DoubleDouble(f_hi[1], f_lo[1]))
    # --- Y_v and Y_(v+1), up to that factor -----
    p, q = _steed_continued_fraction(v, x)
    y = dd_div(dd_sub(dd_mul(p, j), j_derivative), q)
    y_derivative = dd_add(dd_mul(q, j), dd_mul(p, y))
    y_next = dd_sub(dd_mul(v_over_x, y), y_derivative)
    # --- Y_nu -----------------------------------
    return normalize_miller_value(_forward_recurrence_of_bessel_yv(v, x, n, y, y_next), s, factor)


@numba.njit
def _steed_continued_fraction(v: float, x: float) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``p`` and ``q`` with ``p + i*q = (J_v' + i*Y_v')/(J_v + i*Y_v)``, for ``x >= _TEMME_MAX_X``.

    The function evaluates the continued fraction::

        p + i*q = -1/(2*x) + i + (i/x)*a_1/(b_1 + a_2/(b_2 + a_3/(b_3 + ...)))

    with ``a_k = (k - 1/2)^2 - v^2`` and ``b_k = 2*(x + k*i)``, by Lentz's method in double-double. It ports
    Boost.Math's function ``CF2_jy`` of ``bessel_jy.hpp``. The number of steps grows as ``x`` falls.
    """
    v_squared = two_product(v, v)
    zero = DoubleDouble(0.0, 0.0)
    fraction = ComplexDoubleDouble(dd_div_float(DoubleDouble(-0.5, 0.0), x), DoubleDouble(1.0, 0.0))
    # the 1st numerator, i*a_1/x, is imaginary, and the others are real
    a = ComplexDoubleDouble(zero, dd_div_float(dd_sub(DoubleDouble(0.25, 0.0), v_squared), x))
    c = fraction
    d = ComplexDoubleDouble(zero, zero)
    k = 1.0
    is_converged = False
    while not is_converged:
        # --- c = b + a/c and d = 1/(b + a*d) ----
        a_over_c = cdd_mul(a, cdd_reciprocal(c))
        c = ComplexDoubleDouble(dd_add_float(a_over_c.re, 2.0 * x), dd_add_float(a_over_c.im, 2.0 * k))
        a_times_d = cdd_mul(a, d)
        d = cdd_reciprocal(
            ComplexDoubleDouble(dd_add_float(a_times_d.re, 2.0 * x), dd_add_float(a_times_d.im, 2.0 * k))
        )
        # --- the fraction up to this step -------
        ratio = cdd_mul(c, d)
        fraction = cdd_mul(fraction, ratio)
        is_converged = abs((ratio.re.hi - 1.0) + ratio.re.lo) + abs(ratio.im.hi) < 1e-31
        k += 1.0
        a = ComplexDoubleDouble(dd_sub(DoubleDouble((k - 0.5) ** 2, 0.0), v_squared), zero)
    return fraction.re, fraction.im
