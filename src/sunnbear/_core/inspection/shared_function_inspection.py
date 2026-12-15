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

    A consumer that renders the formulas' LaTeX takes the KaTeX macro of each shared function's command from the
    inspections that `of_all_shared_functions` returns.

    Attributes:
        presentation: The function's name, its notation, its definition and its texts for a reader.
    """

    presentation: SharedFunctionPresentation

    @property
    def formulas(self) -> tuple[Formula, ...]:
        """Return the formulas whose math uses the function, in the order of `FormulaRegistry.formulas`."""
        formulas = []
        for formula in FormulaRegistry.formulas():
            formula_presentation = FormulaPresentationRegistry.presentation_of(formula)
            if formula_presentation is not None and self.presentation in formula_presentation.shared_functions:
                formulas.append(formula)
        return tuple(formulas)

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def of_all_shared_functions(cls) -> tuple[Self, ...]:
        """Return the inspection of each registered shared function, in the order of their registration."""
        return tuple(cls(presentation) for presentation in SharedFunctionPresentationRegistry.presentations())
