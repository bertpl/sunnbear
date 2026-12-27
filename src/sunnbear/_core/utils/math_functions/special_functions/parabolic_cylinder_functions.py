"""This module holds the parabolic cylinder functions ``D_nu(x)`` and ``V(alpha, x)``, for every real ``x``.

Both solve ``y'' = (x^2/4 + order)*y``, with the ``order`` that the DLMF calls ``a``. ``D_nu(x)`` is the DLMF's
``U(order, x)`` at ``order = -nu - 1/2``.

For a large ``x``, ``U`` falls to 0 about as ``exp(-x^2/4)``, and ``V`` grows about as ``exp(x^2/4)``. Between, both
have waves if the order is negative.

The module computes both functions for ``x > 0``, and gets the values for ``x < 0`` from them:

- **U for x > 0:** from Tricomi's confluent hypergeometric function;
- **V for x > 0:** from 2 power series of Kummer's function ``M``, or an expansion for a large ``x``;
- **both for x < 0:** as a combination of ``U`` and ``V`` at ``|x|`` (DLMF 12.2.15 and 12.2.16);
- **both next to 0:** from the value and the slope at 0.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/12).
"""

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div,
    dd_log,
    dd_mul,
    dd_mul_float,
    dd_power,
    dd_sin_pi,
    dd_times_exp,
    two_sum,
)

from .confluent_hypergeometric import dd_tricomi_u
from .confluent_hypergeometric.series import hypergeometric_2f0_series, kummer_m_power_series
from .gamma import dd_reciprocal_gamma

_ONE = DoubleDouble(1.0, 0.0)
_TWO = DoubleDouble(2.0, 0.0)
_ONE_HALF = DoubleDouble(0.5, 0.0)
_THREE_HALVES = DoubleDouble(1.5, 0.0)
# These constants hold their values to a relative error of about 2^-106; mpmath computed them at 50 digits.
_SQRT_PI = DoubleDouble(1.772453850905516, -7.666586499825799e-17)
_SQRT_TWO_OVER_PI = DoubleDouble(0.7978845608028654, -4.98465440455546e-17)

# Next to 0, x^2 can underflow, and Tricomi's function has no value at 0.
_NEXT_TO_ZERO_MAX_ABS_X = 0.01
# At `_EXPANSION_MIN_X`, the smallest term of the divergent series is still too large for most orders.
_EXPANSION_MIN_X = 8.0
# Beyond `_U_UNDERFLOW_MIN_X`, U(order, x) is below exp(-745), and rounds to 0, for every order from -67 up.
_U_UNDERFLOW_MIN_X = 64.0


@numba.njit
def dd_parabolic_cylinder_d(nu: float, x: DoubleDouble) -> DoubleDouble:
    """Return the parabolic cylinder function ``D_nu(x)``.

    For a `nu` from -30 to 40 and any `x`, the relative error is below 1e-16, except:

    - **next to a zero of ``D_nu``,** where the error is at most that of a relative change of 1e-19 in `x`;
    - **where ``|D_nu(x)|`` is below about 1e-290,** where the result loses digits.

    For a `nu` that is not a whole number from 0 up, ``|D_nu(x)|`` grows on the left. It overflows float64 below an `x`
    between -56 and -51, or further left for a `nu` very close to such a number; the result is then NaN.
    """
    order = two_sum(-nu, -0.5)
    if x.hi > _NEXT_TO_ZERO_MAX_ABS_X:
        return _multiple_of_u(_ONE, order, x)
    elif x.hi >= -_NEXT_TO_ZERO_MAX_ABS_X:
        return _solution_from_value_and_slope_at_0(order, *_u_value_and_slope_at_0(order), x)
    else:
        # U(order, -t) = -sin(pi*order)*U(order, t) + pi/Gamma(1/2 + order)*V(order, t), DLMF 12.2.15
        t = DoubleDouble(-x.hi, -x.lo)
        minus_order = DoubleDouble(-order.hi, -order.lo)
        factor_of_v = dd_mul(DD_PI, dd_reciprocal_gamma(dd_add_float(order, 0.5)))
        return dd_add(_multiple_of_u(dd_sin_pi(minus_order), order, t), _multiple_of_v(factor_of_v, order, t))


@numba.njit
def dd_parabolic_cylinder_v(alpha: float, x: DoubleDouble) -> DoubleDouble:
    """Return the parabolic cylinder function ``V(alpha, x)``, whose 1st parameter the DLMF calls ``a``.

    For an `alpha` from -40 to 30 and any `x`, the relative error is below 1e-16, except:

    - **next to a zero of ``V``,** where the error is at most that of a relative change of 1e-19 in `x`;
    - **where ``|V(alpha, x)|`` is below about 1e-290,** where the result loses digits.

    ``|V(alpha, x)|`` grows on both sides, but at a whole `alpha` only on the right, and falls to 0 on the left. It
    overflows float64 beyond an ``|x|`` between 48 and 60, or further left for an `alpha` very close to a whole number;
    the result is then infinite or NaN.
    """
    order = DoubleDouble(alpha, 0.0)
    if x.hi > _NEXT_TO_ZERO_MAX_ABS_X:
        return _multiple_of_v(_ONE, order, x)
    elif x.hi >= -_NEXT_TO_ZERO_MAX_ABS_X:
        return _solution_from_value_and_slope_at_0(order, *_v_value_and_slope_at_0(order), x)
    else:
        # V(order, -t) = cos(pi*order)/Gamma(1/2 - order)*U(order, t) + sin(pi*order)*V(order, t), DLMF 12.2.16
        t = DoubleDouble(-x.hi, -x.lo)
        cosine = dd_sin_pi(two_sum(alpha, 0.5))
        factor_of_u = dd_mul(cosine, dd_reciprocal_gamma(two_sum(0.5, -alpha)))
        return dd_add(_multiple_of_u(factor_of_u, order, t), _multiple_of_v(dd_sin_pi(order), order, t))


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _multiple_of_u(factor: DoubleDouble, order: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return ``factor*U(order, x)`` for ``x > 0``, also where ``U`` alone underflows float64.

    `x` may not be so small that ``x^2`` underflows.

    With ``z = x^2/2`` and Tricomi's function ``U`` of 3 arguments, ``U(order, x)`` is
    ``2^(-order/2 - 3/4)*x*exp(-z/2)*U(order/2 + 3/4, 3/2, z)`` (DLMF 12.7.14).
    """
    if x.hi > _U_UNDERFLOW_MIN_X:
        return DoubleDouble(0.0, 0.0)
    z = dd_mul_float(dd_mul(x, x), 0.5)
    half_order_plus_three_quarters = dd_add_float(dd_mul_float(order, 0.5), 0.75)
    power_of_2 = dd_div(_ONE, dd_power(_TWO, half_order_plus_three_quarters))
    tricomi_u = dd_tricomi_u(half_order_plus_three_quarters, _THREE_HALVES, z)
    return dd_times_exp(dd_mul(dd_mul(dd_mul(factor, power_of_2), x), tricomi_u), dd_mul_float(z, -0.5))


@numba.njit
def _multiple_of_v(factor: DoubleDouble, order: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return ``factor*V(order, x)`` for ``x > 0``, also where ``V`` alone overflows float64; 0 for a `factor` of 0.

    For a large ``x``, with ``z = x^2/2``, ``V(order, x)`` is
    ``sqrt(2/pi)*x^(order - 1/2)*exp(z/2)*2F0(1/4 - order/2, 3/4 - order/2; ; 1/z)`` (DLMF 12.9.2).
    """
    if factor.hi == 0.0:
        return factor
    if x.hi > _EXPANSION_MIN_X:
        z = dd_mul_float(dd_mul(x, x), 0.5)
        minus_half_order = dd_mul_float(order, -0.5)
        has_converged, series = hypergeometric_2f0_series(
            dd_add_float(minus_half_order, 0.25), dd_add_float(minus_half_order, 0.75), dd_div(_ONE, z)
        )
        if has_converged:
            exponent = dd_add(dd_mul(dd_add_float(order, -0.5), dd_log(x)), dd_mul_float(z, 0.5))
            return dd_times_exp(dd_mul(dd_mul(factor, _SQRT_TWO_OVER_PI), series), exponent)
    return dd_mul(factor, _solution_from_value_and_slope_at_0(order, *_v_value_and_slope_at_0(order), x))


@numba.njit
def _solution_from_value_and_slope_at_0(
    order: DoubleDouble, value_at_0: DoubleDouble, slope_at_0: DoubleDouble, x: DoubleDouble
) -> DoubleDouble:
    """Return, at `x`, the solution of ``y'' = (x^2/4 + order)*y`` with the given value and slope at 0.

    With ``z = x^2/2`` and Kummer's function ``M``, it is ``exp(-z/2)`` times
    ``value_at_0*M(order/2 + 1/4, 1/2, z) + slope_at_0*x*M(order/2 + 3/4, 3/2, z)`` (DLMF 12.7.12 and 12.7.13).
    """
    z = dd_mul_float(dd_mul(x, x), 0.5)
    half_order = dd_mul_float(order, 0.5)
    even_part = dd_mul(value_at_0, kummer_m_power_series(dd_add_float(half_order, 0.25), _ONE_HALF, z))
    odd_part = dd_mul(slope_at_0, kummer_m_power_series(dd_add_float(half_order, 0.75), _THREE_HALVES, z))
    return dd_times_exp(dd_add(even_part, dd_mul(odd_part, x)), dd_mul_float(z, -0.5))


@numba.njit
def _u_value_and_slope_at_0(order: DoubleDouble) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``U(order, 0)`` and ``U'(order, 0)``.

    They are ``sqrt(pi)*2^(-order/2 - 1/4)/Gamma(3/4 + order/2)`` (DLMF 12.2.6) and
    ``-sqrt(pi)*2^(-order/2 + 1/4)/Gamma(1/4 + order/2)`` (DLMF 12.2.7).
    """
    half_order = dd_mul_float(order, 0.5)
    minus_half_order = dd_mul_float(order, -0.5)
    value = dd_mul(
        dd_power(_TWO, dd_add_float(minus_half_order, -0.25)), dd_reciprocal_gamma(dd_add_float(half_order, 0.75))
    )
    minus_slope = dd_mul(
        dd_power(_TWO, dd_add_float(minus_half_order, 0.25)), dd_reciprocal_gamma(dd_add_float(half_order, 0.25))
    )
    return dd_mul(_SQRT_PI, value), dd_mul(DoubleDouble(-_SQRT_PI.hi, -_SQRT_PI.lo), minus_slope)


@numba.njit
def _v_value_and_slope_at_0(order: DoubleDouble) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``V(order, 0)`` and ``V'(order, 0)``.

    They are ``pi*2^(order/2 + 1/4)/(Gamma(3/4 - order/2)^2*Gamma(1/4 + order/2))`` (DLMF 12.2.8) and
    ``pi*2^(order/2 + 3/4)/(Gamma(1/4 - order/2)^2*Gamma(3/4 + order/2))`` (DLMF 12.2.9).
    """
    half_order = dd_mul_float(order, 0.5)
    minus_half_order = dd_mul_float(order, -0.5)
    value_factor = dd_reciprocal_gamma(dd_add_float(minus_half_order, 0.75))
    value = dd_mul(dd_mul(value_factor, value_factor), dd_reciprocal_gamma(dd_add_float(half_order, 0.25)))
    slope_factor = dd_reciprocal_gamma(dd_add_float(minus_half_order, 0.25))
    slope = dd_mul(dd_mul(slope_factor, slope_factor), dd_reciprocal_gamma(dd_add_float(half_order, 0.75)))
    return (
        dd_mul(dd_mul(DD_PI, dd_power(_TWO, dd_add_float(half_order, 0.25))), value),
        dd_mul(dd_mul(DD_PI, dd_power(_TWO, dd_add_float(half_order, 0.75))), slope),
    )
