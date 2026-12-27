"""This module computes in mpmath, for tests, the Weierstrass functions ``p``, ``zeta`` and ``sigma``.

mpmath has none of the 3. The lattice is that of the module `weierstrass_elliptic_functions`: its period along the real
axis is 2, and ``q1 = 1 - q`` gives the other through the nome ``q``.

The functions sum or multiply over the columns of the lattice, which are the lines through the even numbers parallel to
the imaginary axis. These sums and products converge fast unless ``q1`` is extremely close to 1. Their formulas follow
from DLMF 23.8.3, 23.8.4, 23.8.5 and 23.8.7, for the lattice with its 2 periods swapped (https://dlmf.nist.gov/23.8).

Every function works at mpmath's current precision.
"""

import math

import mpmath


def mpmath_weierstrass_p_difference(x: mpmath.mpf, r: mpmath.mpf, q1: float) -> mpmath.mpf:
    """Return ``p(x) - p(r)``."""
    return _p_without_constant(x, q1) - _p_without_constant(r, q1)


def mpmath_weierstrass_zeta(x: mpmath.mpf, q1: float) -> mpmath.mpf:
    """Return ``zeta(x)``."""
    rate, n_columns_per_side = rate_and_n_columns_per_side(q1)
    j, s = _nearest_even_index_and_offset(x)
    total = mpmath.coth(rate * s) + mpmath.fsum(
        mpmath.coth(rate * (s + 2 * k)) + mpmath.coth(rate * (s - 2 * k)) for k in range(1, n_columns_per_side + 1)
    )
    return _linear_coefficient(q1) * x + rate * (2 * j + total)


def mpmath_weierstrass_sigma(x: mpmath.mpf, q1: float) -> mpmath.mpf:
    """Return ``sigma(x)``, from its value at the offset from the nearest even number (DLMF 23.2.17)."""
    rate, n_columns_per_side = rate_and_n_columns_per_side(q1)
    j, s = _nearest_even_index_and_offset(x)
    linear_coefficient = _linear_coefficient(q1)
    value = mpmath.sinh(rate * s) / rate * mpmath.exp(linear_coefficient * s**2 / 2)
    for k in range(1, n_columns_per_side + 1):
        value *= mpmath.sinh(rate * (2 * k + s)) * mpmath.sinh(rate * (2 * k - s)) / mpmath.sinh(2 * k * rate) ** 2
    return (-1) ** j * value * mpmath.exp(2 * j * (linear_coefficient + rate) * (s + j))


def rate_and_n_columns_per_side(q1: float) -> tuple[mpmath.mpf, int]:
    """Return ``rate = -pi^2/(2*ln(q))``, and the number of columns on each side of x that the sums need.

    The term of a column falls by the factor ``exp(-4*rate)`` from one column to the next.
    """
    rate = -(mpmath.pi**2) / (2 * mpmath.log1p(-mpmath.mpf(q1)))
    return rate, int(mpmath.mp.dps * math.log(10.0) / (4 * rate)) + 3


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _p_without_constant(x: mpmath.mpf, q1: float) -> mpmath.mpf:
    """Return ``p(x)`` plus a constant that depends only on `q1`."""
    rate, n_columns_per_side = rate_and_n_columns_per_side(q1)
    _, s = _nearest_even_index_and_offset(x)
    return rate**2 * mpmath.fsum(
        mpmath.csch(rate * (s - 2 * k)) ** 2 for k in range(-n_columns_per_side, n_columns_per_side + 1)
    )


def _linear_coefficient(q1: float) -> mpmath.mpf:
    """Return the coefficient of the linear term of ``zeta`` for the lattice with its periods swapped."""
    rate, n_columns_per_side = rate_and_n_columns_per_side(q1)
    total = mpmath.fsum(mpmath.csch(2 * rate * k) ** 2 for k in range(1, n_columns_per_side + 1))
    return rate**2 * (2 * total - mpmath.mpf(1) / 3)


def _nearest_even_index_and_offset(x: mpmath.mpf) -> tuple[int, mpmath.mpf]:
    """Return the whole number ``j`` with ``2*j`` nearest to `x`, and ``x - 2*j``."""
    j = int(mpmath.nint(x / 2))
    return j, x - 2 * j
