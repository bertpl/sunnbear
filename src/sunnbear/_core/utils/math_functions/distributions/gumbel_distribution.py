"""This module holds the log-density functions, the CDF and the quantile function of the Gumbel distribution.

The functions use ``p(y) = exp(-y - e^-y)``, the density, which needs no normalizing constant. It falls doubly
exponentially on the left and exponentially on the right of its mode at 0. The CDF is ``F(y) = exp(-e^-y)``.
"""

import math
import sys

import numba

from sunnbear._core.utils.math_functions.elementary_functions import expm1_minus_argument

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
def gumbel_log_density_ratio(offset: float, r: float) -> float:
    """Return ``log p(r + offset) - log p(r)``, with full precision next to ``offset = 0``.

    The ratio is ``-offset - e^-r*expm1(-offset)``, written as ``offset*expm1(-r) - e^-r*(expm1(-offset) + offset)``:
    next to the mode, the 2 linear terms of the 1st form cancel, and the 2nd form keeps full precision. Where ``e^-(r +
    offset)`` overflows, ``p(r + offset)`` lies far below the smallest float, and the ratio is minus infinity.
    """
    if -(r + offset) > _LOG_LARGEST_FLOAT:
        return -math.inf
    else:
        return offset * math.expm1(-r) - math.exp(-r) * expm1_minus_argument(-offset)


@numba.njit
def gumbel_log_density_derivative(y: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``expm1(-y) = e^-y - 1``, or infinity where ``e^-y`` overflows."""
    if -y > _LOG_LARGEST_FLOAT:
        return math.inf
    else:
        return math.expm1(-y)


@numba.njit
def gumbel_cdf(y: float) -> float:
    """Return the CDF ``F(y) = exp(-e^-y)``, or 0 where ``e^-y`` overflows."""
    if -y > _LOG_LARGEST_FLOAT:
        return 0.0
    else:
        return math.exp(-math.exp(-y))


@numba.njit
def gumbel_quantile(p: float) -> float:
    """Return the inverse of the Gumbel CDF, ``-log(-log(p))``: the ``y`` with ``F(y) = p``, for ``0 < p < 1``."""
    return -math.log(-math.log(p))


@numba.njit
def gumbel_cdf_difference(offset: float, r: float) -> float:
    """Return ``F(r + offset) - F(r)``, with full precision also next to ``offset = 0``.

    The ratio ``F(r + offset)/F(r)`` is ``exp(z)``, with ``z = e^-r - e^-(r + offset) = -e^-r*expm1(-offset)``. Where
    ``|z| <= 1``, the difference is ``F(r)*expm1(z)``. Elsewhere the 2 values of ``F`` differ by more than a factor e,
    and they are subtracted; where ``e^-r*expm1(-offset)`` would overflow, ``|z|`` lies far above 1.
    """
    if -r + max(-offset, 0.0) < _LOG_LARGEST_FLOAT:
        z = -math.exp(-r) * math.expm1(-offset)
    else:
        z = math.copysign(math.inf, offset)
    if abs(z) <= 1.0:
        return gumbel_cdf(r) * math.expm1(z)
    else:
        return gumbel_cdf(r + offset) - gumbel_cdf(r)
