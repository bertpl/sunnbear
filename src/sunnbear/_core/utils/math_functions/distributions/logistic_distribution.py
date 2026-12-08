"""This module holds the functions of the logistic distribution: its log-density, the logistic function and softplus.

The log-density functions use ``p(y) = e^-y/(1 + e^-y)^2 = sech(y/2)^2/4``, the logistic density, which needs no
normalizing constant. The logistic function ``1/(1 + e^-y)`` is the distribution's CDF, and softplus,
``log(1 + e^y)``, its integral; the module also holds the difference of 2 values of softplus.

Each function here except `softplus_difference` is computed from ``exp`` of an argument of at most 0, so it does not
overflow for any finite argument; `softplus_difference` overflows where ``expm1(dy)`` does.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import abs_value_difference

# Up to this |delta|, with delta = |r + u| - |r|, `logistic_log_density_ratio` uses the form
# -2*log1p(2*sinh(delta/4)^2 + tanh(|r|/2)*sinh(delta/2)), which keeps full precision next to u = 0. Beyond this
# |delta|, the 2 terms inside log1p are large and cancel where delta < 0, with r + u closer to the mode than r, and
# sinh overflows where delta > 0; there the function uses the form in which delta enters exactly.
_HIGHEST_ABS_DELTA_OF_SINH_FORM = 1.0


@numba.njit
def logistic_log_density(y: float) -> float:
    """Return ``log p(y) = -|y| - 2*log1p(e^-|y|)``."""
    t = abs(y)
    return -t - 2.0 * math.log1p(math.exp(-t))


@numba.njit
def logistic_log_density_ratio(u: float, r: float) -> float:
    """Return ``log p(r + u) - log p(r)``, with full precision next to ``u = 0``.

    With ``delta = |r + u| - |r|`` from `abs_value_difference`, the ratio is
    ``-2*log1p(2*sinh(delta/4)^2 + tanh(|r|/2)*sinh(delta/2))``, from ``cosh(A + B)/cosh(A) = cosh(B) +
    tanh(A)*sinh(B)``. For ``|delta|`` above `_HIGHEST_ABS_DELTA_OF_SINH_FORM`, where that form loses precision, it is
    ``-delta - 2*(log1p(e^-|r + u|) - log1p(e^-|r|))``.
    """
    delta = abs_value_difference(r, u)
    if abs(delta) <= _HIGHEST_ABS_DELTA_OF_SINH_FORM:
        return -2.0 * math.log1p(2.0 * math.sinh(0.25 * delta) ** 2 + math.tanh(0.5 * abs(r)) * math.sinh(0.5 * delta))
    else:
        return -delta - 2.0 * (math.log1p(math.exp(-abs(r + u))) - math.log1p(math.exp(-abs(r))))


@numba.njit
def logistic_log_density_derivative(y: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-tanh(y/2)``."""
    return -math.tanh(0.5 * y)


@numba.njit
def logistic(y: float) -> float:
    """Return the logistic function ``1/(1 + e^-y)``, between 0 and 1."""
    if y >= 0.0:
        return 1.0 / (1.0 + math.exp(-y))
    else:
        exp_y = math.exp(y)
        return exp_y / (1.0 + exp_y)


@numba.njit
def softplus(y: float) -> float:
    """Return softplus, ``log(1 + e^y)``, computed as ``max(y, 0) + log1p(e^-|y|)``."""
    return max(y, 0.0) + math.log1p(math.exp(-abs(y)))


@numba.njit
def softplus_difference(y: float, dy: float) -> float:
    """Return ``softplus(y + dy) - softplus(y)``, with full precision next to ``dy = 0``.

    The difference equals ``log1p(logistic(y)*expm1(dy))``, which keeps full precision next to ``dy = 0``;
    subtracting the 2 values of softplus would cancel their leading digits there. Where the argument of ``log1p`` lies
    below -1/2, it nears -1 and ``log1p`` would lose precision; there the 2 values differ by more than ``log(2)``, and
    the function subtracts them directly.
    """
    argument = logistic(y) * math.expm1(dy)
    if argument > -0.5:
        return math.log1p(argument)
    else:
        return softplus(y + dy) - softplus(y)
