"""This module holds what the tests need to compute the Jacobi theta functions in mpmath at a nome close to 1."""

import math

import mpmath


def n_digits_of_cancellation(q1: float) -> float:
    """Return how many digits mpmath's series of a theta function can lose at the nome ``q = 1 - q1``."""
    return math.pi**2 / (-math.log1p(-q1) * math.log(10.0))


def mpmath_jacobi_theta_1_by_gaussian_sum(x: mpmath.mpf, q1: float) -> mpmath.mpf:
    """Return ``theta_1(x, 1 - q1)`` as the sum of Gaussian functions of Jacobi's imaginary transformation.

    mpmath's own ``jtheta`` takes too long for a ``q1`` close to 0. The equation is DLMF 20.7.30. The function works at
    mpmath's current precision.
    """
    minus_log_q = -mpmath.log1p(-mpmath.mpf(q1))
    nearest_peak_index = int(mpmath.nint(x / mpmath.pi - 0.5))
    total = mpmath.fsum(
        (-1) ** k * mpmath.exp(-((x - (k + mpmath.mpf(0.5)) * mpmath.pi) ** 2) / minus_log_q)
        for k in range(nearest_peak_index - 6, nearest_peak_index + 7)
    )
    return mpmath.sqrt(mpmath.pi / minus_log_q) * total


def mpmath_jacobi_theta_3_by_gaussian_sum(x: mpmath.mpf, q1: float) -> mpmath.mpf:
    """Return ``theta_3(x, 1 - q1)`` as the sum of Gaussian functions of Jacobi's imaginary transformation.

    mpmath's own ``jtheta`` takes too long for a ``q1`` close to 0. The equation is DLMF 20.7.32. The function works at
    mpmath's current precision.
    """
    minus_log_q = -mpmath.log1p(-mpmath.mpf(q1))
    nearest_peak_index = int(mpmath.nint(x / mpmath.pi))
    peaks = range(nearest_peak_index - 6, nearest_peak_index + 7)
    total = mpmath.fsum(mpmath.exp(-((x - k * mpmath.pi) ** 2) / minus_log_q) for k in peaks)
    return mpmath.sqrt(mpmath.pi / minus_log_q) * total
