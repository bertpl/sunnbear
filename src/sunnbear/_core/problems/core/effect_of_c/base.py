"""`EffectOfC` is the base class of the ways in which a formula applies its parameter ``c``."""

from abc import ABC, abstractmethod
from collections.abc import Mapping

from .curve_shifts_per_unit_of_c import CurveShiftsPerUnitOfC


# ==================================================================================================
#  EffectOfC
# ==================================================================================================
class EffectOfC(ABC):
    """`EffectOfC` is a way in which a formula applies ``c``, as each formula declares in `Formula.effect_of_c`.

    The declaration states what the formula's code does; each subclass is 1 way. A formula whose ``c`` moves x may also
    multiply the function's values by a positive factor ``g(c)``, which moves no root, as in
    ``f(x, c) = g(c)*f(x - s*c, 0)``.

    Every declaration gives its `sentence` and a test problem's shifts of its curve per unit of ``c``
    (`compute_curve_shifts_per_unit_of_c`), whatever its subclass.
    """

    @property
    @abstractmethod
    def sentence(self) -> str:
        """Return the way of applying ``c`` as a sentence for a reader.

        The sentence names the way and gives no amount, such as how far ``c`` shifts the function.
        """

    @property
    def has_declared_curve_shifts(self) -> bool:
        """Return whether the declaration gives a test problem's shifts of its curve per unit of ``c``.

        This default gives none.
        """
        return False

    def compute_curve_shifts_per_unit_of_c(self, params: Mapping[str, float]) -> CurveShiftsPerUnitOfC | None:
        """Return how far a test problem's curve moves per unit of ``c``, or None if the declaration does not state it.

        Only a way whose ``c`` moves the curve by an amount linear in ``c``, with no factor on the function's values,
        can give the shifts, and only where the formula declares their amounts; this default gives none.

        Args:
            params: The test problem's parameter values, keyed by the formula's parameter names.
        """
        return None

    def validate_against_param_names(self, param_names: tuple[str, ...]) -> None:
        """Check that the declaration names only parameters of the formula.

        This default checks nothing, because the base class names no parameter. `Formula` calls this method when a
        concrete formula class is defined.

        Raises:
            ValueError: In a subclass, if the declaration names a parameter that is not in `param_names`.
        """
        return
