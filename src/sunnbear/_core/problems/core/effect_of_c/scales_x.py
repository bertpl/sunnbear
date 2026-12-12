"""`ScalesX` is the way of applying ``c`` that scales the function along the x-axis."""

from dataclasses import dataclass

from .base import EffectOfC


# ==================================================================================================
#  ScalesX
# ==================================================================================================
@dataclass(frozen=True)
class ScalesX(EffectOfC):
    """`ScalesX` is the way of applying ``c`` that scales the function along the x-axis.

    The formula's code computes ``f(x, c) = g(c)*f(x*k(c), 0)``, for a function ``k`` of ``c`` alone and a positive
    factor ``g(c)``, which moves no root. Its `compute_curve_shifts_per_unit_of_c` returns None.
    """

    @property
    def sentence(self) -> str:
        """Return the way of applying ``c`` as a sentence for a reader."""
        return "Scales the function along the x-axis."
