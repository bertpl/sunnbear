"""This module holds the logistic distribution's log-density functions, the logistic function, the logit and softplus.

The log-density functions use ``p(y) = e^-y/(1 + e^-y)^2 = sech(y/2)^2/4``, the logistic density, which needs no
normalizing constant.

The logistic function ``1/(1 + e^-y)`` is the distribution's CDF, and softplus, ``log(1 + e^y)``, its integral; the
module also holds the difference of 2 values of the CDF and of softplus. The logit, ``log(p/(1 - p))``, is the inverse
of the CDF.

Each function of ``y`` here except the 2 differences is computed from ``exp`` of an argument of at most 0, so it does
not overflow for any finite argument. `logistic_cdf_difference` also calls ``expm1``, with an argument of magnitude at
most 1. `softplus_difference` calls ``expm1`` with an argument of at most `_HIGHEST_DY_OF_LOG1P_FORM`, so that call does
not overflow either.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import abs_value_difference

# Up to this |offset|, `logistic_cdf_difference` computes the difference as the product of its docstring; beyond it, the
# 2 values of the CDF's tail on the side of r differ by at least a factor 1.46, and their difference loses at most 2
# bits.
_HIGHEST_ABS_OFFSET_OF_PRODUCT_FORM = 1.0

# Up to this |delta|, with delta = |r + offset| - |r|, `logistic_log_density_ratio` uses the form
# -2*log1p(2*sinh(delta/4)^2 + tanh(|r|/2)*sinh(delta/2)), which keeps full precision next to offset = 0. Beyond this
# |delta|, the 2 terms inside log1p are large and cancel where delta < 0, with r + offset closer to the mode than r, and
# sinh overflows where delta > 0; there the function uses the form in which delta enters exactly.
_HIGHEST_ABS_DELTA_OF_SINH_FORM = 1.0

# Up to this dy, `softplus_difference` uses the form log1p(logistic(y)*expm1(dy)), because expm1(dy) overflows above
# dy = 709.78.
_HIGHEST_DY_OF_LOG1P_FORM = 700.0

# Below this y, `softplus_difference` uses the form log1p(logistic(y)*expm1(dy)) only up to dy = 1, because logistic(y)
# loses digits below y = -708.4, and is 0 below y = -745.1. Up to dy = 1, subtracting the 2 values of softplus would
# cancel their leading digits, and the difference is below 1e-303 there.
_LOWEST_Y_OF_LOG1P_FORM_FOR_DY_ABOVE_1 = -700.0


@numba.njit
def logistic_log_density(y: float) -> float:
    """Return ``log p(y) = -|y| - 2*log1p(e^-|y|)``."""
    t = abs(y)
    return -t - 2.0 * math.log1p(math.exp(-t))


@numba.njit
def logistic_log_density_ratio(offset: float, r: float) -> float:
    """Return ``log p(r + offset) - log p(r)``, with full precision next to ``offset = 0``.

    With ``delta = |r + offset| - |r|`` from `abs_value_difference`, the ratio is
    ``-2*log1p(2*sinh(delta/4)^2 + tanh(|r|/2)*sinh(delta/2))``, from ``cosh(A + B)/cosh(A) = cosh(B) +
    tanh(A)*sinh(B)``. For ``|delta|`` above `_HIGHEST_ABS_DELTA_OF_SINH_FORM`, where that form loses precision, it is
    ``-delta - 2*(log1p(e^-|r + offset|) - log1p(e^-|r|))``.
    """
    delta = abs_value_difference(r, offset)
    if abs(delta) <= _HIGHEST_ABS_DELTA_OF_SINH_FORM:
        return -2.0 * math.log1p(2.0 * math.sinh(0.25 * delta) ** 2 + math.tanh(0.5 * abs(r)) * math.sinh(0.5 * delta))
    else:
        return -delta - 2.0 * (math.log1p(math.exp(-abs(r + offset))) - math.log1p(math.exp(-abs(r))))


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
def logit(p: float) -> float:
    """Return the logit ``log(p/(1 - p))``, the inverse of the logistic function, for ``0 < p < 1``."""
    return math.log(p) - math.log(1.0 - p)


@numba.njit
def logistic_cdf_difference(offset: float, r: float) -> float:
    """Return ``F(r + offset) - F(r)``, with ``F`` the logistic function, with full precision next to ``r``.

    Up to ``|offset| = _HIGHEST_ABS_OFFSET_OF_PRODUCT_FORM`` the difference is the product ``F(r)*F(-(r +
    offset))*expm1(offset)``, whose 3 factors each keep full precision. Further out, it is the difference of the 2
    values of the CDF's tail on the side of ``r``: of ``F`` where ``r <= 0``, and of ``1 - F(y) = F(-y)`` otherwise.
    """
    if abs(offset) <= _HIGHEST_ABS_OFFSET_OF_PRODUCT_FORM:
        return logistic(r) * logistic(-(r + offset)) * math.expm1(offset)
    elif r <= 0.0:
        return logistic(r + offset) - logistic(r)
    else:
        return logistic(-r) - logistic(-(r + offset))


@numba.njit
def softplus(y: float) -> float:
    """Return softplus, ``log(1 + e^y)``, computed as ``max(y, 0) + log1p(e^-|y|)``."""
    return max(y, 0.0) + math.log1p(math.exp(-abs(y)))


@numba.njit
def softplus_difference(y: float, dy: float) -> float:
    """Return ``softplus(y + dy) - softplus(y)``, with full precision next to ``dy = 0``, for any finite arguments.

    The difference equals ``log1p(logistic(y)*expm1(dy))``, which keeps full precision next to ``dy = 0``;
    subtracting the 2 values of softplus would cancel their leading digits there.

    Where the argument of ``log1p`` lies below -1/2, it nears -1 and ``log1p`` would lose precision; there the 2 values
    differ by more than ``log(2)``, and the function subtracts them directly. The subtraction loses about
    ``log2(y/|dy|)`` bits where ``y`` is larger than ``|dy|``.
    """
    if y >= 0.0 and dy > _HIGHEST_DY_OF_LOG1P_FORM:
        # softplus(t) is t + softplus(-t), so the difference is dy plus the difference of 2 values of at most log(2),
        # and no digits are lost where y is large
        return dy + (softplus(-(y + dy)) - softplus(-y))
    elif dy > _HIGHEST_DY_OF_LOG1P_FORM or (y < _LOWEST_Y_OF_LOG1P_FORM_FOR_DY_ABOVE_1 and dy > 1.0):
        # softplus(y) is below 1/2 of softplus(y + dy), so the subtraction loses at most 1 bit
        return softplus(y + dy) - softplus(y)
    else:
        argument = logistic(y) * math.expm1(dy)
        if argument > -0.5:
            return math.log1p(argument)
        else:
            return softplus(y + dy) - softplus(y)
