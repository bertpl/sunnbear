"""This module holds the difference of 2 values of a density, computed from their logarithms."""

import math

import numba

_LOG_2 = math.log(2.0)


@numba.njit
def density_difference(log_density_at_root: float, log_density_at_y: float, log_ratio: float) -> float:
    """Return ``p(y) - p(r)`` from ``log p(r)``, ``log p(y)`` and ``log_ratio = log p(y) - log p(r)``.

    `log_ratio` is computed with full precision next to the root, so for ``log_ratio <= log(2)`` the difference is
    ``p(r)*expm1(log_ratio)``.

    Above ``log(2)``, or for a NaN `log_ratio`, the function subtracts the 2 values: they differ by more than a factor
    2, so their difference loses at most 1 bit, and ``expm1`` of a large `log_ratio` cannot overflow while ``p(r)`` is
    tiny.
    """
    if log_ratio <= _LOG_2:
        return math.exp(log_density_at_root) * math.expm1(log_ratio)
    else:
        return math.exp(log_density_at_y) - math.exp(log_density_at_root)
