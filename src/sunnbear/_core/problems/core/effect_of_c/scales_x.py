"""`ScalesX` is the way of applying ``c`` that scales the function along the x-axis."""

from dataclasses import dataclass

from .base import EffectOfC


# ==================================================================================================
#  ScalesX
# ==================================================================================================
@dataclass(frozen=True)
class ScalesX(EffectOfC):
    """`ScalesX` is the way of applying ``c`` that scales the function along the x-axis.

    The formula's code computes ``f(x, c) = f(x*k(c), 0)``, for a function ``k`` of ``c`` alone. The declaration gives
    no shifts of the curve.
    """

    @property
    def sentence(self) -> str:
        """Return the way of applying ``c`` as a sentence for a reader."""
        return "Scales the function along the x-axis."
