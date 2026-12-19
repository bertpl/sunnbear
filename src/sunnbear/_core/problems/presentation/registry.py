"""This module holds the registries of the formulas' presentations and of the shared functions' presentations."""

from collections.abc import Iterable
from typing import TYPE_CHECKING, ClassVar

from sunnbear._core.problems.core import Formula

from .latex_template import LatexTemplate
from .shared_function_group import SharedFunctionGroup

# type-only: formula_presentation and shared_function_presentation import this module at runtime, so a runtime import
# would be circular
if TYPE_CHECKING:
    from .formula_presentation import FormulaPresentation
    from .shared_function_presentation import SharedFunctionPresentation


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

    _presentations_by_command: ClassVar[dict[str, "SharedFunctionPresentation"]] = {}

    @classmethod
    def register_presentations(cls, *presentations: "SharedFunctionPresentation") -> None:
        """Register the presentations of 1 or more shared functions, then check how each one uses the others.

        The checks run after all of them are registered, so that they also cover a definition that uses a shared
        function that comes later in the same call: a command that is not registered when the checks run is not
        checked.

        Raises:
            ValueError: If another registered presentation has the same command as one of `presentations`, or if
                `SharedFunctionPresentation.validate_written_shared_functions` rejects one of them.
        """
        for presentation in presentations:
            if presentation.command in cls._presentations_by_command:
                raise ValueError(
                    f"The command {presentation.command} stands for 2 shared functions: "
                    f"{cls._presentations_by_command[presentation.command].name!r} and {presentation.name!r}."
                )
            cls._presentations_by_command[presentation.command] = presentation
        for presentation in presentations:
            presentation.validate_written_shared_functions()

    @classmethod
    def presentations_used_by(cls, latex_texts: Iterable[str]) -> tuple["SharedFunctionPresentation", ...]:
        """Return the presentations of the shared functions that LaTeX texts use, directly or through other ones.

        A text uses a shared function when it writes the function's command; a shared function uses another one when
        its `definition` writes the other's command.

        The order is breadth-first: the functions that the texts write
        come first, in the order of their first use, then the ones that their definitions write, and so on.
        """
        commands = list(
            dict.fromkeys(
                command for text in latex_texts for command, _ in LatexTemplate(text).commands_with_argument_counts
            )
        )
        presentations_by_command: dict[str, SharedFunctionPresentation] = {}
        # breadth-first: the loop also visits the commands that it appends
        for command in commands:
            presentation = cls.presentation_of(command)
            if presentation is not None and command not in presentations_by_command:
                presentations_by_command[command] = presentation
                commands += [
                    used_command
                    for used_command, _ in LatexTemplate(presentation.definition).commands_with_argument_counts
                    if used_command not in commands
                ]
        return tuple(presentations_by_command.values())

    @classmethod
    def validate_argument_counts(cls, latex_texts: Iterable[str], *, owner_name: str) -> None:
        """Check that each text gives each registered shared function's command as many arguments as the function has.

        Raises:
            ValueError: If a command has more or fewer arguments in braces than its function.
        """
        for text in latex_texts:
            for command, n_arguments in LatexTemplate(text).commands_with_argument_counts:
                presentation = cls.presentation_of(command)
                if presentation is not None:
                    presentation.validate_argument_count(n_arguments, text=text, owner_name=owner_name)

    @classmethod
    def presentation_of(cls, command: str) -> "SharedFunctionPresentation | None":
        r"""Return the presentation of the shared function with this command, such as ``\splitslope``, or None."""
        return cls._presentations_by_command.get(command)

    @classmethod
    def presentations(cls) -> tuple["SharedFunctionPresentation", ...]:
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
