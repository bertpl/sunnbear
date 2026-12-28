"""This module holds `DoubleDouble`, a number held as the unevaluated sum of 2 float64 values, with pi and 2*pi."""

from fractions import Fraction
from typing import NamedTuple


class DoubleDouble(NamedTuple):
    """A `DoubleDouble` is the unevaluated sum ``hi + lo`` of 2 float64 values, with about 106 significant bits.

    Every double-double argument or result of a function of this package is normalized: ``hi`` is ``hi + lo`` rounded
    to the nearest float64, so ``|lo|`` is at most half an ulp of ``hi``, and ``hi`` alone is the value rounded to
    float64. ``DoubleDouble(x, 0.0)`` is the normalized double-double of a float64 ``x``.

    numba compiles a `DoubleDouble` as a tuple of 2 floats, but not the methods of the class, so the operations on it
    are module-level functions.
    """

    hi: float
    lo: float

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_fraction(cls, value: Fraction) -> "DoubleDouble":
        """Return the normalized double-double nearest to `value`, with a relative error of at most about 2^-106.

        This method runs in plain Python only, for a module's import-time constants.
        """
        hi = float(value)
        return cls(hi, float(value - Fraction(hi)))


# ==================================================================================================
#  Constants
# ==================================================================================================
# `DD_PI` holds pi to a relative error of about 2^-107.
DD_PI = DoubleDouble(3.141592653589793, 1.2246467991473532e-16)
# Doubling both parts is exact, so `DD_TWO_PI` holds 2*pi to the same relative error.
DD_TWO_PI = DoubleDouble(2.0 * DD_PI.hi, 2.0 * DD_PI.lo)
