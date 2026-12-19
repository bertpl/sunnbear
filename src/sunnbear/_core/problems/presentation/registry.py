"""This module holds the registries of the formulas' presentations and of the shared functions' presentations."""

from typing import TYPE_CHECKING, ClassVar

from sunnbear._core.problems.core import Formula

from .shared_function_group import SharedFunctionGroup
from .shared_function_presentation import SharedFunctionPresentation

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


# ==================================================================================================
#  SharedFunctionPresentationRegistry
# ==================================================================================================
class SharedFunctionPresentationRegistry:
    """`SharedFunctionPresentationRegistry` finds the presentation of a shared function by its LaTeX command.

    A `FormulaPresentation` looks up the commands of its texts when its class is defined, so a shared function
    must be registered before the modules of the formulas that use it are imported.
    """

    _presentations_by_command: ClassVar[dict[str, SharedFunctionPresentation]] = {}

    @classmethod
    def register_presentation(cls, presentation: SharedFunctionPresentation) -> None:
        """Register the presentation of a shared function.

        Raises:
            ValueError: If another registered presentation has the same command.
        """
        if presentation.command in cls._presentations_by_command:
            raise ValueError(
                f"The command {presentation.command} stands for 2 shared functions: "
                f"{cls._presentations_by_command[presentation.command].name!r} and {presentation.name!r}."
            )
        cls._presentations_by_command[presentation.command] = presentation

    @classmethod
    def presentation_of(cls, command: str) -> SharedFunctionPresentation | None:
        r"""Return the presentation of the shared function with this command, such as ``\splitslope``, or None."""
        return cls._presentations_by_command.get(command)

    @classmethod
    def presentations(cls) -> tuple[SharedFunctionPresentation, ...]:
        """Return every registered presentation, group by group in the order of `SharedFunctionGroup`'s members.

        Within a group, the presentations keep the order of their registration.
        """
        group_order = list(SharedFunctionGroup)
        # the sort is stable, so each group keeps the order of registration
        return tuple(
            sorted(
                cls._presentations_by_command.values(), key=lambda presentation: group_order.index(presentation.group)
            )
        )
