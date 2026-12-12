"""`ShiftsOrStretchesX` is the way of applying ``c`` that shifts x, or stretches it about an end of the domain."""

from dataclasses import dataclass

from .base import EffectOfC


# ==================================================================================================
#  ShiftsOrStretchesX
# ==================================================================================================
@dataclass(frozen=True)
class ShiftsOrStretchesX(EffectOfC):
    """`ShiftsOrStretchesX` is the way of applying ``c`` that shifts x, or stretches it about an end of the domain.

    The formula's code computes ``f(x, c) = g(c)*f(x - s*c, 0)``, for a constant ``s`` and a positive factor ``g(c)``,
    which moves no root, unless the shift moves an end ``e`` of the function's domain toward the nearer bound of the
    interval.

    Then it computes ``g(c)*f(e + (x - e)*k(c), 0)``, with ``k(c) = (x0 - e)/(x0 + s*c - e)`` and ``x0`` the root at
    ``c = 0``. This stretches x about ``e``, which stays in place, and moves the root to ``x0 + s*c`` as the shift would
    move it, so no end comes closer to its bound than at ``c = 0``.

    Its `compute_curve_shifts_per_unit_of_c` returns None.
    """

    @property
    def sentence(self) -> str:
        """Return the way of applying ``c`` as a sentence for a reader."""
        return (
            "Shifts the function along the x-axis, or stretches it about an end of its domain when the shift would "
            "move that end toward the nearer bound of the interval."
        )
