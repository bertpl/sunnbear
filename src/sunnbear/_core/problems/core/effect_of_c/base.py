"""`EffectOfC` is the base class of the ways in which a formula applies its parameter ``c``."""

from abc import ABC, abstractmethod
from collections.abc import Mapping

from .curve_shifts_per_unit_of_c import CurveShiftsPerUnitOfC


# ==================================================================================================
#  EffectOfC
# ==================================================================================================
class EffectOfC(ABC):
    """`EffectOfC` is a way in which a formula applies ``c``, as each formula declares in `Formula.effect_of_c`.

    The declaration states what the formula's code does; each subclass is 1 way. A formula that declares `ScalesX` or
    `ShiftsOrStretchesX` may also multiply the function's values by a positive factor ``g(c)``, which moves no root, as
    in ``f(x, c) = g(c)*f(x*k(c), 0)``; a `ShiftsXOrY` may not, because its curve must be an exact shift.
    """

    @property
    @abstractmethod
    def sentence(self) -> str:
        """Return the way of applying ``c`` as a sentence for a reader.

        The sentence names the way and gives no amount, such as how far ``c`` shifts the function.
        """

    def compute_curve_shifts_per_unit_of_c(self, params: Mapping[str, float]) -> CurveShiftsPerUnitOfC | None:
        """Return how far a test problem's curve moves per unit of ``c``, or None if the declaration does not state it.

        Only a way of applying ``c`` that moves the curve by an amount linear in ``c``, with no factor on the function's
        values, can give the shifts: `ShiftsXOrY`.

        Args:
            params: The test problem's parameter values, keyed by the formula's parameter names.
        """
        return None

    def validate_against_param_names(self, param_names: tuple[str, ...]) -> None:
        """Check that the declaration names only parameters of the formula.

        `Formula` calls this method when a concrete formula class is defined.

        Raises:
            ValueError: In a subclass, if the declaration names a parameter that is not in `param_names`.
        """
        return
