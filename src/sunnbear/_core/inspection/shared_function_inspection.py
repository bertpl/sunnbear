"""`SharedFunctionInspection` gathers what a reader sees of 1 function that several formulas share."""

from dataclasses import dataclass
from typing import Self

from sunnbear._core.problems.core import Formula, FormulaRegistry
from sunnbear._core.problems.presentation import (
    FormulaPresentationRegistry,
    SharedFunctionPresentation,
    SharedFunctionPresentationRegistry,
)


# ==================================================================================================
#  SharedFunctionInspection
# ==================================================================================================
@dataclass(frozen=True)
class SharedFunctionInspection:
    """`SharedFunctionInspection` gathers what a reader sees of 1 shared function, for a consumer such as a website.

    Attributes:
        presentation: The function's name, its notation, its definition and its texts for a reader.
    """

    presentation: SharedFunctionPresentation

    @property
    def used_shared_function_presentations(self) -> tuple[SharedFunctionPresentation, ...]:
        """Return the presentations of the shared functions that the function's definition uses.

        The result also holds the presentations of the shared functions that those functions' definitions use, and so
        on.
        """
        return self.presentation.used_shared_function_presentations

    @property
    def formulas(self) -> tuple[Formula, ...]:
        """Return the formulas whose math uses the function, in the order of `FormulaRegistry.formulas`.

        The formulas include those that use the function only through another shared function.
        """
        formulas = []
        for formula in FormulaRegistry.formulas():
            formula_presentation = FormulaPresentationRegistry.presentation_of(formula)
            if (
                formula_presentation is not None
                and self.presentation in formula_presentation.used_shared_function_presentations
            ):
                formulas.append(formula)
        return tuple(formulas)

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def of_all_shared_functions(cls) -> tuple[Self, ...]:
        """Return the inspection of each registered shared function, in the order of `SharedFunctionGroup`'s members.

        Within a group, the inspections keep the order in which their presentations were registered.
        """
        return tuple(cls(presentation) for presentation in SharedFunctionPresentationRegistry.presentations())
