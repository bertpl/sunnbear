"""This module holds each distribution's CDF difference ``F(y) - F(r)`` in mpmath, from the tail on the side of r.

Each function takes ``(r, y, *shape)`` as mpmath numbers, in the form of the distribution's module in
`sunnbear._core.utils.math_functions.distributions`: at scale 1. It subtracts 2 tail probabilities on the side of ``r``:
of ``F`` where ``F(r) <= 1/2``, and of ``1 - F`` otherwise. The precision that the caller sets with `mpmath.workdps`
then suffices also where ``F(r)`` is close to 1, where 2 values of ``F`` would cancel to 0 far in the upper tail.
"""

import mpmath


def _normal_cdf_difference(r, y):
    """Return ``Phi(y) - Phi(r)``."""
    if r >= 0:
        return mpmath.ncdf(-r) - mpmath.ncdf(-y)
    else:
        return mpmath.ncdf(y) - mpmath.ncdf(r)


def _gamma_cdf_difference(r, y, k):
    """Return ``F(y) - F(r)`` of the gamma distribution of shape `k`."""
    if mpmath.gammainc(k, 0, r, regularized=True) <= 0.5:
        return mpmath.gammainc(k, 0, y, regularized=True) - mpmath.gammainc(k, 0, r, regularized=True)
    else:
        return mpmath.gammainc(k, r, mpmath.inf, regularized=True) - mpmath.gammainc(k, y, mpmath.inf, regularized=True)


# MPMATH_CDF_DIFFERENCES maps a distribution's prefix, as in its module's function names, to its CDF difference.
MPMATH_CDF_DIFFERENCES = {
    "normal": _normal_cdf_difference,
    "gamma": _gamma_cdf_difference,
}
