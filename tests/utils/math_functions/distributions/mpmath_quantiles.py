"""This module holds the mpmath quantile functions that the tests of the distributions and of the formulas share."""

import mpmath


def mpmath_generalized_extreme_value_quantile(p: mpmath.mpf, xi: float) -> mpmath.mpf:
    """Return the quantile of the generalized extreme value distribution at the probability `p`, for ``0 <= p < 1``.

    `p` may also be 1 for ``xi < 0``.
    """
    if p == 0:
        minus_log_p = mpmath.inf
    else:
        minus_log_p = -mpmath.log(p)
    if xi == 0:
        return -mpmath.log(minus_log_p)
    else:
        return (minus_log_p ** (-mpmath.mpf(xi)) - 1) / mpmath.mpf(xi)
