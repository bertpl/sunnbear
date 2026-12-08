"""This module holds the log-density functions of the generalized normal distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = exp(-|y|^beta)``, the density without its normalizing constant, with ``beta`` the
exponent: a cusp below 1, the Laplace density at 1, the normal density at 2, and a flat top as it grows.
"""

import math
import sys

import numba

from sunnbear._core.utils.math_functions.elementary import abs_value_difference, sign

# Where ``beta*log|y|`` exceeds this value, ``|y|^beta`` overflows.
_LOG_LARGEST_FLOAT = math.log(sys.float_info.max)

# Where the exponent ``beta*log1p(delta/|r|)`` reaches this value, with ``delta = |r + u| - |r|``, ``|r + u|^beta`` is
# more than e times ``|r|^beta``: `generalized_normal_log_density_ratio` then subtracts the 2 log-densities, which
# differ enough to lose no precision, and never calls ``expm1`` with an exponent that could overflow.
_HIGHEST_EXPONENT_OF_EXPM1_FORM = 1.0


@numba.njit
def generalized_normal_log_density(y: float, beta: float) -> float:
    """Return ``log p(y) = -|y|^beta``, or minus infinity where the power overflows.

    The function checks for the overflow itself, because without numba's compilation, Python's power raises there.
    """
    t = abs(y)
    if t > 0.0 and beta * math.log(t) > _LOG_LARGEST_FLOAT:
        return -math.inf
    else:
        return -(t**beta)


@numba.njit
def generalized_normal_log_density_ratio(u: float, r: float, beta: float) -> float:
    """Return ``log p(r + u) - log p(r)``, with full precision next to ``u = 0``, for ``r != 0``.

    With ``delta = |r + u| - |r|`` from `abs_value_difference`, the ratio is ``-|r|^beta*expm1(beta*log1p(delta/|r|))``;
    at the mode, where ``delta/|r| = -1``, it is ``|r|^beta``. Where ``|r + u|^beta`` exceeds ``e*|r|^beta``, the ratio
    is the difference of the 2 log-densities.
    """
    log_density_at_root = generalized_normal_log_density(r, beta)
    relative_change = abs_value_difference(r, u) / abs(r)
    if relative_change <= -1.0:
        return -log_density_at_root  # r + u = 0, the mode
    elif beta * math.log1p(relative_change) < _HIGHEST_EXPONENT_OF_EXPM1_FORM:
        return log_density_at_root * math.expm1(beta * math.log1p(relative_change))
    else:
        return generalized_normal_log_density(r + u, beta) - log_density_at_root


@numba.njit
def generalized_normal_log_density_derivative(y: float, beta: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-beta*sign(y)*|y|^(beta - 1)``.

    At the mode ``y = 0`` the function returns 0, the derivative for ``beta > 1``; for ``beta <= 1`` the derivative does
    not exist there. Where the power overflows, the function returns an infinity.
    """
    t = abs(y)
    if t == 0.0:
        return 0.0
    else:
        log_magnitude = math.log(beta) + (beta - 1.0) * math.log(t)
        if log_magnitude > _LOG_LARGEST_FLOAT:
            return -sign(y) * math.inf
        else:
            return -sign(y) * math.exp(log_magnitude)
