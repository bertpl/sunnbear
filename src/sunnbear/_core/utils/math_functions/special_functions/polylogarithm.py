"""This module holds the polylogarithm ``Li_s(x)``, the sum over ``k >= 1`` of ``x^k/k^s``, continued to ``x < -1``.

``Li_s`` generalizes the logarithm: ``Li_1(x)`` is ``-ln(1 - x)``. It has a root at 0, which is its only root for an
order ``s`` of at least -1. For ``x < 1``, the function computes ``Li_s(x)`` in 1 of 2 ways:

- **for ``|x|`` up to 1/4:** the sum itself, which needs at most about 30 terms there;
- **elsewhere:** an integral with a positive integrand, so that nothing cancels at any ``x`` or ``s``.

The integral follows from ``Li_s(x) = x/Gamma(s) * integral over t > 0 of t^(s - 1)/(exp(t) - x)`` (equation 25.12.11 of
the NIST Digital Library of Mathematical Functions, DLMF), by an integration by parts and the substitution
``exp(t) = 1 + z``, with ``z = (1 - x)*exp(w)``::

    Li_s(x) = x/((1 - x)*Gamma(s + 1)) * integral over all real w of ln(1 + z)^s * exp(w)/(1 + exp(w))^2

- The integration by parts extends the formula from orders above 0 to orders above -1.
- After the substitution, the integrand is analytic for ``|Im(w)| < pi`` at every ``x < 1``, so the trapezoidal rule
  converges equally fast at each of them, with the same step.
- For ``s < 0``, the integrand falls only as ``exp((1 + s)*w)`` toward ``w = -infinity``, ever more slowly as ``s``
  nears -1, so the trapezoidal rule would need ever more steps. The module therefore subtracts ``z^s`` from
  ``ln(1 + z)^s``. The difference is positive, and with it the integrand falls faster, as ``exp((2 + s)*w)``.
- For ``s < 0``, the module then adds the integral of ``z^s`` in closed form, ``(1 - x)^s*Gamma(1 + s)*Gamma(1 - s)``.
  Its factor ``Gamma(1 + s)`` cancels against the ``Gamma(s + 1)`` in the denominator of the formula above, so at
  ``s = -1`` that term alone gives ``Li_-1(x) = x/(1 - x)^2``.

Source: the formulas of the DLMF (https://dlmf.nist.gov/25.12).
"""

import math

import numba

from .gamma import gamma_function
from .zeta import riemann_zeta

# The function's accuracy is verified for orders from `_LOWEST_ORDER` to `_HIGHEST_ORDER`, and for ``x`` from
# `_LOWEST_X` on. At an order below -1, the function has a 2nd root. Next to that root, the integral and the closed form
# would cancel in their sum, which would lose accuracy.
_LOWEST_ORDER = -1.0
_HIGHEST_ORDER = 4.0
_LOWEST_X = -1e100
# Up to this ``|x|``, the power series needs far fewer terms than the trapezoidal rule needs steps.
_HIGHEST_ABS_X_OF_POWER_SERIES = 0.25
# The power series stops at the first term below this fraction of the sum.
_SERIES_TOLERANCE = 1e-17
# The poles of the integrand at ``Im(w) = pi`` make the error of the trapezoidal rule fall as ``exp(-2*pi^2/step)``.
# This step keeps the relative error of the rule below 1e-18.
_STEP_OF_W = 0.4
# The rule runs from `_LOWEST_W` to `_HIGHEST_W_FOR_X_UP_TO_0`. For ``x > 0``, the upper end lies ``-ln(1 - x)`` higher,
# because ``ln(1 + z)`` grows exponentially up to ``w = -ln(1 - x)``. Beyond both ends, the integrand is below 1e-17 of
# its integral.
_LOWEST_W = -40.0
_HIGHEST_W_FOR_X_UP_TO_0 = 60.0


@numba.njit
def polylogarithm(x: float, s: float) -> float:
    """Return ``Li_s(x)`` for ``x <= 1`` and a real order ``s`` from -1 to 4, to a relative accuracy of 1e-14.

    At ``x = 1``, the result is ``zeta(s)`` for ``s > 1`` and infinite for ``s <= 1``. The function takes about 5
    microseconds per value, and far less for ``|x|`` up to 1/4.

    The function returns NaN:

    - for ``x > 1``, where ``Li_s`` is not real;
    - for an order outside ``[-1, 4]``, and for ``x`` below -1e100, where its accuracy is not verified;
    - when an argument is NaN.
    """
    if not (_LOWEST_ORDER <= s <= _HIGHEST_ORDER and _LOWEST_X <= x <= 1.0):
        return math.nan
    elif abs(x) <= _HIGHEST_ABS_X_OF_POWER_SERIES:
        return _polylogarithm_by_power_series(x, s)
    elif x < 1.0:
        return _polylogarithm_by_integral(x, s)
    elif s > 1.0:
        return riemann_zeta(s)
    else:
        return math.inf


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _polylogarithm_by_power_series(x: float, s: float) -> float:
    """Return ``Li_s(x)`` as ``x + x^2/2^s + x^3/3^s + ...``, for ``|x|`` well below 1."""
    total = x
    power_of_x = x
    k = 1.0
    while True:
        k += 1.0
        power_of_x *= x
        term = power_of_x * math.pow(k, -s)
        total += term
        if abs(term) <= _SERIES_TOLERANCE * abs(total):
            return total


@numba.njit
def _polylogarithm_by_integral(x: float, s: float) -> float:
    """Return ``Li_s(x)`` for ``x < 1`` from the integral of the module's docstring, by the trapezoidal rule."""
    one_minus_x = 1.0 - x
    highest_w = _HIGHEST_W_FOR_X_UP_TO_0 + max(0.0, -math.log(one_minus_x))
    n_steps = math.ceil((highest_w - _LOWEST_W) / _STEP_OF_W)
    total = 0.0
    for i in range(n_steps + 1):
        exp_w = math.exp(_LOWEST_W + i * _STEP_OF_W)
        z = one_minus_x * exp_w
        value = math.pow(math.log1p(z), s)
        if s < 0.0:
            # the integral of z^s is left out of the sum here, and added in closed form below
            value -= math.pow(z, s)
        total += value * exp_w / ((1.0 + exp_w) * (1.0 + exp_w))
    # 1/Gamma(s + 1) is computed as (s + 1)/Gamma(s + 2), because Gamma(s + 1) has a pole at s = -1
    integral_divided_by_gamma = _STEP_OF_W * total * (s + 1.0) / gamma_function(s + 2.0)
    if s < 0.0:
        # this is the integral of z^s, divided by Gamma(s + 1)
        integral_divided_by_gamma += math.pow(one_minus_x, s) * gamma_function(1.0 - s)
    return x / one_minus_x * integral_divided_by_gamma
