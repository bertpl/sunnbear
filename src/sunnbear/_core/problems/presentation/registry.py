"""`FormulaPresentationRegistry` holds the presentation of each formula that has one."""

from typing import TYPE_CHECKING, ClassVar

from sunnbear._core.problems.core import Formula

# type-only: formula_presentation imports this module at runtime, so a runtime import would be circular
if TYPE_CHECKING:
    from .formula_presentation import FormulaPresentation


# ==================================================================================================
#  FormulaPresentationRegistry
# ==================================================================================================
class FormulaPresentationRegistry:
    """`FormulaPresentationRegistry` finds the presentation of a formula.

    `FormulaPresentation.__init_subclass__` calls `register_presentation`, so the registry holds a formula's
    presentation as soon as the module that defines the presentation is imported. A shipped formula's module defines
    both the formula and its presentation.
    """

    _presentations_by_formula_cls: ClassVar[dict[type[Formula], "FormulaPresentation"]] = {}

    @classmethod
    def register_presentation(cls, presentation_cls: "type[FormulaPresentation]") -> None:
        """Instantiate a presentation class and register it for its formula's class.

        Raises:
            ValueError: If the formula's class already has a registered presentation.
        """
        formula_cls = presentation_cls.formula_cls
        existing_presentation = cls._presentations_by_formula_cls.get(formula_cls)
        if existing_presentation is not None:
            raise ValueError(
                f"{formula_cls.__name__} has 2 presentations: {type(existing_presentation).__name__} and "
                f"{presentation_cls.__name__}."
            )
        cls._presentations_by_formula_cls[formula_cls] = presentation_cls()

    @classmethod
    def presentation_of(cls, formula: Formula) -> "FormulaPresentation | None":
        """Return the presentation of `formula`, or None for a formula whose class has none."""
        return cls._presentations_by_formula_cls.get(type(formula))
