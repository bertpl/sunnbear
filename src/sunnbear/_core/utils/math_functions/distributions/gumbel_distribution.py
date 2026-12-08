"""This module holds the log-density functions of the Gumbel distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = exp(-y - e^-y)``, the density, which needs no normalizing constant. It falls doubly
exponentially on the left and exponentially on the right of its mode at 0.
"""

import math
import sys

import numba

from sunnbear._core.utils.math_functions.elementary import expm1_minus_argument

# Where ``-y`` exceeds this value, ``e^-y`` overflows.
_LOG_LARGEST_FLOAT = math.log(sys.float_info.max)


@numba.njit
def gumbel_log_density(y: float) -> float:
    """Return ``log p(y) = -y - e^-y``, or minus infinity where ``e^-y`` overflows."""
    if -y > _LOG_LARGEST_FLOAT:
        return -math.inf
    else:
        return -y - math.exp(-y)


@numba.njit
def gumbel_log_density_ratio(u: float, r: float) -> float:
    """Return ``log p(r + u) - log p(r)``, with full precision next to ``u = 0``.

    The ratio is ``-u - e^-r*expm1(-u)``, written as ``u*expm1(-r) - e^-r*(expm1(-u) + u)``: next to the mode, the 2
    linear terms of the 1st form cancel, and the 2nd form keeps full precision. Where ``e^-(r + u)`` overflows, ``p(r +
    u)`` lies far below the smallest float, and the ratio is minus infinity.
    """
    if -(r + u) > _LOG_LARGEST_FLOAT:
        return -math.inf
    else:
        return u * math.expm1(-r) - math.exp(-r) * expm1_minus_argument(-u)


@numba.njit
def gumbel_log_density_derivative(y: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``expm1(-y) = e^-y - 1``, or infinity where ``e^-y`` overflows."""
    if -y > _LOG_LARGEST_FLOAT:
        return math.inf
    else:
        return math.expm1(-y)
