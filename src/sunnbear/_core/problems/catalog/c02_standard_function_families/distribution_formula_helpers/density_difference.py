"""This module holds the difference of 2 values of a density, from their logarithms or at an end of its support."""

import math

import numba

# A density's value never exceeds this limit, even next to a pole, in the same way as `SignedReciprocalPower` caps its
# value at its own pole: a solver multiplies function values and their differences, and a product of 3 differences of
# values of this size is still finite.
HIGHEST_DENSITY_VALUE = 1e100

_LOG_2 = math.log(2.0)
_LOG_HIGHEST_DENSITY_VALUE = math.log(HIGHEST_DENSITY_VALUE)


@numba.njit
def density_difference(log_density_at_root: float, log_density_at_y: float, log_density_ratio: float) -> float:
    """Return ``p(y) - p(r)`` from ``log p(r)``, ``log p(y)`` and ``log_density_ratio = log p(y) - log p(r)``.

    `log_density_ratio` is computed with full precision next to the root, so for ``log_density_ratio <= log(2)`` the
    difference is ``p(r)*expm1(log_density_ratio)``.

    Above ``log(2)``, or for a NaN `log_density_ratio`, the function subtracts the 2 values: they differ by more than a
    factor 2, so their difference loses at most 1 bit, and ``expm1`` of a large `log_density_ratio` cannot overflow
    while ``p(r)`` is tiny. Next to a pole, ``p(y)`` is capped at `HIGHEST_DENSITY_VALUE`.
    """
    if log_density_ratio <= _LOG_2:
        return math.exp(log_density_at_root) * math.expm1(log_density_ratio)
    elif log_density_at_y > _LOG_HIGHEST_DENSITY_VALUE:
        return HIGHEST_DENSITY_VALUE - math.exp(log_density_at_root)
    else:
        return math.exp(log_density_at_y) - math.exp(log_density_at_root)


@numba.njit
def power_limit_at_end(exponent_at_end: float) -> float:
    """Return the limit at a support end of a density that behaves as ``z^exponent_at_end`` there.

    ``z`` is the distance to the end, with coefficient 1. The limit is:

    - ``math.inf`` for a negative exponent, a pole;
    - 1 for an exponent of 0;
    - 0 for a positive exponent.
    """
    if exponent_at_end < 0.0:
        return math.inf
    elif exponent_at_end == 0.0:
        return 1.0
    else:
        return 0.0


@numba.njit
def density_difference_off_support(is_at_end: bool, density_at_end: float, log_density_at_root: float) -> float:
    """Return ``p(y) - p(r)`` for ``y`` at an end of the density's support or past it, where ``log p(y)`` is undefined.

    At the end, ``p`` takes `density_at_end`, its limit from inside the support, capped at `HIGHEST_DENSITY_VALUE`, so
    that a pole gives a finite value; past the end, ``p`` is 0.
    """
    if is_at_end:
        density = min(density_at_end, HIGHEST_DENSITY_VALUE)
    else:
        density = 0.0
    return density - math.exp(log_density_at_root)
