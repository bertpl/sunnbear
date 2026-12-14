"""This module holds `DoubleDouble`, a number held as the unevaluated sum of 2 float64 values."""

from fractions import Fraction
from typing import NamedTuple


class DoubleDouble(NamedTuple):
    """A number held as the unevaluated sum ``hi + lo`` of 2 float64 values, with about 106 significant bits.

    Every double-double that a function of this package takes or returns is normalized: ``hi`` is ``hi + lo`` rounded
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

        This method runs in plain Python only, for constants that a module computes when it is imported.
        """
        hi = float(value)
        return cls(hi, float(value - Fraction(hi)))
