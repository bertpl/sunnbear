"""`FormulaInspection` gathers what a reader sees of 1 formula."""

from sunnbear._core.problems.core import Formula, FormulaCategory, FormulaRegistry, Publication
from sunnbear._core.problems.presentation import (
    CurveShiftsPerUnitOfC,
    FormulaLatex,
    FormulaPresentationRegistry,
    ParamDescription,
)

from .recipe_description import RecipeDescription


# ==================================================================================================
#  FormulaInspection
# ==================================================================================================
class FormulaInspection:
    """`FormulaInspection` gathers what a reader sees of 1 formula, for a consumer such as a website.

    The inspection computes nothing itself. Each fact comes from the class that owns its data: the formula's
    presentation renders the LaTeX and the texts, the recipe classes generate their axes' texts, the presentation's
    `EffectOfC` gives the curve shifts, and the registry finds the category and the publication.

    Every text arrives rendered: each placeholder of a parameter is replaced by the parameter's symbol, in sunnbear's
    LaTeX notation, which the docstring of `sunnbear._core.problems.presentation` describes.

    2 members take parameter values, `latex_with_values` and `compute_curve_shifts_per_unit_of_c`: their results
    depend on the formula and the parameter values alone, so they need no test problem.
    """

    def __init__(self, formula: Formula) -> None:
        """Build the inspection of `formula`.

        Raises:
            ValueError: If `formula` has no presentation.
        """
        presentation = FormulaPresentationRegistry.presentation_of(formula)
        if presentation is None:
            raise ValueError(f"{formula.label} has no presentation, so it cannot be inspected.")
        self._formula = formula
        self._presentation = presentation

    # --------------------------------------------------------------------------
    #  The formula and its origin
    # --------------------------------------------------------------------------
    @property
    def formula(self) -> Formula:
        """Return the inspected formula."""
        return self._formula

    @property
    def category(self) -> FormulaCategory:
        """Return the category that holds the formula."""
        return FormulaRegistry.category_of(self._formula)

    @property
    def publication(self) -> Publication | None:
        """Return the publication that the formula comes from, or None for a formula that no publication gives."""
        return FormulaRegistry.publication_of(self._formula)

    @property
    def location_in_publication(self) -> str | None:
        """Return where the formula appears in its publication, or None for a formula that no publication gives."""
        return self._presentation.location_in_publication

    # --------------------------------------------------------------------------
    #  LaTeX and texts
    # --------------------------------------------------------------------------
    @property
    def params(self) -> tuple[ParamDescription, ...]:
        """Return what a reader sees of each parameter, in the formula's order."""
        return self._presentation.param_descriptions

    @property
    def latex_with_symbols(self) -> FormulaLatex:
        """Return the formula's math with each parameter's symbol."""
        return self._presentation.latex_with_symbols

    def latex_with_values(self, param_values: tuple[float, ...]) -> FormulaLatex:
        """Return the formula's math with the values of 1 parameter tuple.

        Args:
            param_values: The parameter values, in the order of `Formula.param_names`.

        Raises:
            ValueError: If `param_values` does not hold 1 value per parameter, or if a value has no spelling.
        """
        return self._presentation.latex_with_values(param_values)

    @property
    def summary(self) -> str:
        """Return the formula's summary."""
        return self._presentation.render_text_with_symbols(self._presentation.summary)

    @property
    def notes(self) -> tuple[str, ...]:
        """Return the formula's notes, each a paragraph for a reader."""
        return tuple(self._presentation.render_text_with_symbols(note) for note in self._presentation.notes)

    @property
    def param_conditions(self) -> tuple[str, ...]:
        """Return the conditions on the formula's parameters, 1 text per independent condition."""
        return tuple(
            self._presentation.render_text_with_symbols(condition) for condition in self._presentation.param_conditions
        )

    @property
    def recipes(self) -> tuple[RecipeDescription, ...]:
        """Return what a reader sees of each recipe of the formula, in the order of `Formula.recipes`."""
        return tuple(
            RecipeDescription.from_recipe(recipe, render_text=self._presentation.render_text_with_symbols)
            for recipe in self._formula.recipes()
        )

    # --------------------------------------------------------------------------
    #  Effect of c
    # --------------------------------------------------------------------------
    @property
    def effect_of_c_sentence(self) -> str:
        """Return the way in which the formula applies ``c``, as a sentence for a reader."""
        return self._presentation.effect_of_c.sentence

    def compute_curve_shifts_per_unit_of_c(self, param_values: tuple[float, ...]) -> CurveShiftsPerUnitOfC | None:
        """Return how far the curve of 1 parameter tuple moves per unit of ``c``, or None where no shifts are declared.

        The result follows from the declared effect of ``c`` and the parameter values alone, without an evaluation of
        f; `CurveShiftsPerUnitOfC` states what the shifts mean.

        Args:
            param_values: The parameter values, in the order of `Formula.param_names`.
        """
        return self._presentation.compute_curve_shifts_per_unit_of_c(param_values)
