"""`SharedFunctionInspection` gathers what a reader sees of 1 function that several formulas share."""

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
class SharedFunctionInspection:
    """`SharedFunctionInspection` gathers what a reader sees of 1 shared function, for a consumer such as a website.

    `of_all_shared_functions` gives the inspection of every shared function. A consumer that renders the formulas'
    LaTeX takes the KaTeX macro of each command from there.
    """

    def __init__(self, presentation: SharedFunctionPresentation) -> None:
        """Build the inspection of the function that `presentation` presents."""
        self._presentation = presentation

    @property
    def presentation(self) -> SharedFunctionPresentation:
        """Return the function's name, its notation, its definition and its texts for a reader."""
        return self._presentation

    @property
    def formulas(self) -> tuple[Formula, ...]:
        """Return the formulas whose math uses the function, in the order of `FormulaRegistry.formulas`."""
        formulas = []
        for formula in FormulaRegistry.formulas():
            formula_presentation = FormulaPresentationRegistry.presentation_of(formula)
            if formula_presentation is not None and self._presentation in formula_presentation.shared_functions:
                formulas.append(formula)
        return tuple(formulas)

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def of_all_shared_functions(cls) -> tuple[Self, ...]:
        """Return the inspection of each registered shared function, in the order of their registration."""
        return tuple(cls(presentation) for presentation in SharedFunctionPresentationRegistry.presentations())
