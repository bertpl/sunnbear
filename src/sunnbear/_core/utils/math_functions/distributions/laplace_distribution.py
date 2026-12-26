"""This module holds the log-density functions and the CDF difference of the Laplace distribution.

The functions use ``p(y) = exp(-|y|)``, the density without its normalizing constant ``1/2``;
`laplace_log_normalized_density` is the logarithm of the normalized density.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import abs_value_difference, sign

_LOG_2 = math.log(2.0)


@numba.njit
def laplace_log_density(y: float) -> float:
    """Return ``log p(y) = -|y|``."""
    return -abs(y)


@numba.njit
def laplace_log_density_ratio(offset: float, r: float) -> float:
    """Return ``log p(r + offset) - log p(r) = -(|r + offset| - |r|)``, by `abs_value_difference`."""
    return -abs_value_difference(r, offset)


@numba.njit
def laplace_log_density_derivative(y: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-sign(y)``, or 0 at the cusp ``y = 0``.

    The derivative does not exist at the cusp.
    """
    return -sign(y)


@numba.njit
def laplace_log_normalized_density(y: float) -> float:
    """Return the logarithm of the normalized density, ``-|y| - log(2)``."""
    return -abs(y) - _LOG_2


@numba.njit
def laplace_cdf_difference(offset: float, r: float) -> float:
    """Return ``F(r + offset) - F(r)``, with full precision also next to ``offset = 0``.

    The CDF is ``F(y) = e^y/2`` for ``y <= 0``, and ``1 - e^-y/2`` above. With ``y = r + offset``:

    - where ``r`` and ``y`` lie on the same side of 0, the difference is computed from ``expm1(offset)``, which keeps
      full precision next to ``offset = 0``;
    - where they lie on opposite sides, it is the sum of 2 terms of the same sign, ``-(expm1(-y) + expm1(r))/2`` for
      ``r < 0 < y``, which do not cancel.
    """
    y = r + offset
    if r <= 0.0 and y <= 0.0:
        return 0.5 * math.exp(r) * math.expm1(offset)
    elif r >= 0.0 and y >= 0.0:
        return -0.5 * math.exp(-r) * math.expm1(-offset)
    elif r < 0.0:
        return -0.5 * (math.expm1(-y) + math.expm1(r))
    else:
        return 0.5 * (math.expm1(y) + math.expm1(-r))
