"""This module holds the helper that the mpmath log-densities and the mpmath CDF differences share."""

import mpmath


def capped_exp_of_minus_y(y):
    """Return ``e^-y`` for a double exponential ``exp(-e^-y)``, with every `y` below -1000 replaced by -1000.

    Far in the left tail, the exponent of ``exp(-e^-y)`` has too many digits for mpmath to compute. At ``y = -1000``,
    the double exponential is about ``10^(-10^434)`` already, so replacing `y` changes no digit of a difference between
    2 values of the CDF or of the density.

    Below -1000, the returned value itself is not ``e^-y``, so a log-density that contains it is correct there only once
    it is exponentiated.
    """
    return mpmath.exp(-max(y, -1000))
