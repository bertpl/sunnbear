"""This module holds the parabolic cylinder functions ``D_nu(x)`` and ``V(alpha, x)``, for every real ``x``.

Both solve ``y'' = (x^2/4 + alpha)*y``, with the ``alpha`` that the NIST Digital Library of Mathematical Functions
(DLMF) calls ``a``. ``D_nu(x)`` is the DLMF's ``U(alpha, x)`` at ``alpha = -nu - 1/2``.

For a large ``x``, ``U`` falls to 0 about as ``exp(-x^2/4)``, and ``V`` grows about as ``exp(x^2/4)``. If ``alpha`` is
negative, both have waves around 0.

The module computes ``U`` and ``V`` for ``x > 0``, and gets the values for ``x < 0`` from those for ``x > 0``:

- **U for x > 0:** from Tricomi's confluent hypergeometric function;
- **V for x > 0:** from 2 power series of Kummer's function ``M``, or an expansion for a large ``x``;
- **both for x < 0:** as a combination of ``U`` and ``V`` at ``|x|`` (DLMF 12.2.15 and 12.2.16);
- **both next to 0:** from the value and the derivative at 0.

Source: the formulas of the DLMF, https://dlmf.nist.gov/12.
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

# Up to `_NEXT_TO_0_MAX_ABS_X`, both functions are computed from their value and derivative at 0, because x^2 can
# underflow there, and Tricomi's function has no value at 0.
_NEXT_TO_0_MAX_ABS_X = 0.01
# At `_EXPANSION_MIN_X`, the smallest term of the expansion's series, which diverges, is still too large for most values
# of `alpha`.
_EXPANSION_MIN_X = 8.0
# Beyond `_U_UNDERFLOW_MIN_X`, U(alpha, x) is below exp(-745), and rounds to 0, for every alpha from -67 up. It is not
# computed there, because Tricomi's function can overflow float64 at a much larger x, and the result would be NaN.
_U_UNDERFLOW_MIN_X = 64.0


@numba.njit
def dd_parabolic_cylinder_d(nu: float, x: DoubleDouble) -> DoubleDouble:
    """Return the parabolic cylinder function ``D_nu(x)``.

    For a `nu` from -30 to 40 and any `x`, the relative error is below 1e-16, except:

    - **next to a zero of ``D_nu``,** where the error is at most the effect on ``D_nu`` of a relative change of 1e-19 in
      `x`;
    - **where ``|D_nu(x)|`` is below about 1e-290,** where the result loses digits.

    ``|D_nu(x)|`` grows on the left, except at ``nu = 0, 1, 2, ...``. It overflows float64 below an `x` between -56 and
    -51, or further left for a `nu` very close to 0, 1, 2, ...; the result is then NaN.
    """
    alpha = two_sum(-nu, -0.5)
    if x.hi > _NEXT_TO_0_MAX_ABS_X:
        return _multiple_of_u(_ONE, alpha, x)
    elif x.hi >= -_NEXT_TO_0_MAX_ABS_X:
        return _solution_from_value_and_derivative_at_0(alpha, *_u_value_and_derivative_at_0(alpha), x)
    else:
        # U(alpha, -t) = -sin(pi*alpha)*U(alpha, t) + pi/Gamma(1/2 + alpha)*V(alpha, t), DLMF 12.2.15
        t = DoubleDouble(-x.hi, -x.lo)
        minus_alpha = DoubleDouble(-alpha.hi, -alpha.lo)
        factor_of_v = dd_mul(DD_PI, dd_reciprocal_gamma(dd_add_float(alpha, 0.5)))
        return dd_add(_multiple_of_u(dd_sin_pi(minus_alpha), alpha, t), _multiple_of_v(factor_of_v, alpha, t))


@numba.njit
def dd_parabolic_cylinder_v(alpha: float, x: DoubleDouble) -> DoubleDouble:
    """Return the parabolic cylinder function ``V(alpha, x)``, whose 1st parameter the DLMF calls ``a``.

    For an `alpha` from -40 to 30 and any `x`, the relative error is below 1e-16, except:

    - **next to a zero of ``V``,** where the error is at most the effect on ``V`` of a relative change of 1e-19 in `x`;
    - **where ``|V(alpha, x)|`` is below about 1e-290,** where the result loses digits.

    ``|V(alpha, x)|`` grows on both sides, except at a whole `alpha`, where it falls to 0 on the left. It overflows
    float64 beyond an ``|x|`` between 48 and 60, or further left for an `alpha` very close to a whole number; the result
    is then infinite or NaN.
    """
    dd_alpha = DoubleDouble(alpha, 0.0)
    if x.hi > _NEXT_TO_0_MAX_ABS_X:
        return _multiple_of_v(_ONE, dd_alpha, x)
    elif x.hi >= -_NEXT_TO_0_MAX_ABS_X:
        return _solution_from_value_and_derivative_at_0(dd_alpha, *_v_value_and_derivative_at_0(dd_alpha), x)
    else:
        # V(alpha, -t) = cos(pi*alpha)/Gamma(1/2 - alpha)*U(alpha, t) + sin(pi*alpha)*V(alpha, t), DLMF 12.2.16
        t = DoubleDouble(-x.hi, -x.lo)
        cosine = dd_sin_pi(two_sum(alpha, 0.5))
        factor_of_u = dd_mul(cosine, dd_reciprocal_gamma(two_sum(0.5, -alpha)))
        return dd_add(_multiple_of_u(factor_of_u, dd_alpha, t), _multiple_of_v(dd_sin_pi(dd_alpha), dd_alpha, t))


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _multiple_of_u(factor: DoubleDouble, alpha: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return ``factor*U(alpha, x)`` for ``x > 0``, also where ``U`` alone underflows float64.

    `x` may not be so small that ``x^2`` underflows.

    With ``z = x^2/2`` and Tricomi's function ``U`` of 3 arguments, ``U(alpha, x)`` is
    ``2^(-alpha/2 - 3/4)*x*exp(-z/2)*U(alpha/2 + 3/4, 3/2, z)`` (DLMF 12.7.14).
    """
    if x.hi > _U_UNDERFLOW_MIN_X:
        return DoubleDouble(0.0, 0.0)
    z = dd_mul_float(dd_mul(x, x), 0.5)
    half_alpha_plus_three_quarters = dd_add_float(dd_mul_float(alpha, 0.5), 0.75)
    power_of_2 = dd_div(_ONE, dd_power(_TWO, half_alpha_plus_three_quarters))
    tricomi_u = dd_tricomi_u(half_alpha_plus_three_quarters, _THREE_HALVES, z)
    return dd_times_exp(dd_mul(dd_mul(dd_mul(factor, power_of_2), x), tricomi_u), dd_mul_float(z, -0.5))


@numba.njit
def _multiple_of_v(factor: DoubleDouble, alpha: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return ``factor*V(alpha, x)`` for ``x > 0``, also where ``V`` alone overflows float64; 0 for a `factor` of 0.

    For a large ``x``, with ``z = x^2/2``, ``V(alpha, x)`` is
    ``sqrt(2/pi)*x^(alpha - 1/2)*exp(z/2)*2F0(1/4 - alpha/2, 3/4 - alpha/2; ; 1/z)`` (DLMF 12.9.2).
    """
    # V can overflow for a large x, and 0 times infinity would give NaN
    if factor.hi == 0.0:
        return factor
    if x.hi > _EXPANSION_MIN_X:
        z = dd_mul_float(dd_mul(x, x), 0.5)
        minus_half_alpha = dd_mul_float(alpha, -0.5)
        is_converged, series = hypergeometric_2f0_series(
            dd_add_float(minus_half_alpha, 0.25), dd_add_float(minus_half_alpha, 0.75), dd_div(_ONE, z)
        )
        if is_converged:
            exponent = dd_add(dd_mul(dd_add_float(alpha, -0.5), dd_log(x)), dd_mul_float(z, 0.5))
            return dd_times_exp(dd_mul(dd_mul(factor, _SQRT_TWO_OVER_PI), series), exponent)
    return dd_mul(factor, _solution_from_value_and_derivative_at_0(alpha, *_v_value_and_derivative_at_0(alpha), x))


@numba.njit
def _solution_from_value_and_derivative_at_0(
    alpha: DoubleDouble, value_at_0: DoubleDouble, derivative_at_0: DoubleDouble, x: DoubleDouble
) -> DoubleDouble:
    """Return, at `x`, the solution of ``y'' = (x^2/4 + alpha)*y`` with the given value and derivative at 0.

    With ``z = x^2/2`` and Kummer's function ``M``, the solution is ``exp(-z/2)`` times
    ``value_at_0*M(alpha/2 + 1/4, 1/2, z) + derivative_at_0*x*M(alpha/2 + 3/4, 3/2, z)`` (DLMF 12.7.12 and 12.7.13).
    """
    z = dd_mul_float(dd_mul(x, x), 0.5)
    half_alpha = dd_mul_float(alpha, 0.5)
    even_part = dd_mul(value_at_0, kummer_m_power_series(dd_add_float(half_alpha, 0.25), _ONE_HALF, z))
    odd_part_over_x = dd_mul(derivative_at_0, kummer_m_power_series(dd_add_float(half_alpha, 0.75), _THREE_HALVES, z))
    return dd_times_exp(dd_add(even_part, dd_mul(odd_part_over_x, x)), dd_mul_float(z, -0.5))


@numba.njit
def _u_value_and_derivative_at_0(alpha: DoubleDouble) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``U(alpha, 0)`` and ``U'(alpha, 0)``.

    They are ``sqrt(pi)*2^(-alpha/2 - 1/4)/Gamma(3/4 + alpha/2)`` (DLMF 12.2.6) and
    ``-sqrt(pi)*2^(-alpha/2 + 1/4)/Gamma(1/4 + alpha/2)`` (DLMF 12.2.7).
    """
    half_alpha = dd_mul_float(alpha, 0.5)
    minus_half_alpha = dd_mul_float(alpha, -0.5)
    value_over_sqrt_pi = dd_mul(
        dd_power(_TWO, dd_add_float(minus_half_alpha, -0.25)), dd_reciprocal_gamma(dd_add_float(half_alpha, 0.75))
    )
    minus_derivative_over_sqrt_pi = dd_mul(
        dd_power(_TWO, dd_add_float(minus_half_alpha, 0.25)), dd_reciprocal_gamma(dd_add_float(half_alpha, 0.25))
    )
    return (
        dd_mul(_SQRT_PI, value_over_sqrt_pi),
        dd_mul(DoubleDouble(-_SQRT_PI.hi, -_SQRT_PI.lo), minus_derivative_over_sqrt_pi),
    )


@numba.njit
def _v_value_and_derivative_at_0(alpha: DoubleDouble) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``V(alpha, 0)`` and ``V'(alpha, 0)``.

    They are ``pi*2^(alpha/2 + 1/4)/(Gamma(3/4 - alpha/2)^2*Gamma(1/4 + alpha/2))`` (DLMF 12.2.8) and
    ``pi*2^(alpha/2 + 3/4)/(Gamma(1/4 - alpha/2)^2*Gamma(3/4 + alpha/2))`` (DLMF 12.2.9).
    """
    half_alpha = dd_mul_float(alpha, 0.5)
    minus_half_alpha = dd_mul_float(alpha, -0.5)
    reciprocal_gamma_in_value = dd_reciprocal_gamma(dd_add_float(minus_half_alpha, 0.75))
    gamma_part_of_value = dd_mul(
        dd_mul(reciprocal_gamma_in_value, reciprocal_gamma_in_value),
        dd_reciprocal_gamma(dd_add_float(half_alpha, 0.25)),
    )
    reciprocal_gamma_in_derivative = dd_reciprocal_gamma(dd_add_float(minus_half_alpha, 0.25))
    gamma_part_of_derivative = dd_mul(
        dd_mul(reciprocal_gamma_in_derivative, reciprocal_gamma_in_derivative),
        dd_reciprocal_gamma(dd_add_float(half_alpha, 0.75)),
    )
    return (
        dd_mul(dd_mul(DD_PI, dd_power(_TWO, dd_add_float(half_alpha, 0.25))), gamma_part_of_value),
        dd_mul(dd_mul(DD_PI, dd_power(_TWO, dd_add_float(half_alpha, 0.75))), gamma_part_of_derivative),
    )
