"""`ShiftsSinePhase` is the way of applying ``c`` that shifts the phase of a sine within the function."""

from dataclasses import dataclass

from .base import EffectOfC


# ==================================================================================================
#  ShiftsSinePhase
# ==================================================================================================
@dataclass(frozen=True)
class ShiftsSinePhase(EffectOfC):
    """`ShiftsSinePhase` is the way of applying ``c`` that shifts the phase of a sine within the function.

    The formula's code subtracts ``c`` from the argument of a sine, as in ``sin(g(x) - c)`` for a function ``g`` of x
    alone. Unless ``g`` is linear, the curve does not move by an amount proportional to ``c``, so
    `ShiftsSinePhase.compute_curve_shifts_per_unit_of_c` returns None, and only the formula's own test cases check the
    declaration.
    """

    @property
    def sentence(self) -> str:
        """Return the way of applying ``c`` as a sentence for a reader."""
        return "Shifts the phase of the sine."
