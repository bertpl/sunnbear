"""`FormulaInspection` gathers what a reader sees of 1 formula."""

from sunnbear._core.problems.core import Formula, FormulaCategory, FormulaRegistry
from sunnbear._core.problems.presentation import (
    CurveShiftsPerUnitOfC,
    EffectOfC,
    FormulaLatex,
    FormulaPresentationRegistry,
    ParamDescription,
    SharedFunctionPresentation,
)
from sunnbear._core.publications import Publication

from .recipe_description import RecipeDescription


# ==================================================================================================
#  FormulaInspection
# ==================================================================================================
class FormulaInspection:
    r"""`FormulaInspection` gathers what a reader sees of 1 formula, for a consumer such as a website.

    The inspection computes nothing itself: each fact comes from the class that owns its data.

    Every text that names a parameter is returned rendered: each placeholder ``\param{name}`` is replaced by the
    parameter's symbol, in sunnbear's LaTeX notation, which the docstring of `sunnbear._core.problems.presentation`
    describes.

    The members that take parameter values, `latex_with_values` and `compute_curve_shifts_per_unit_of_c`, need no test
    problem: their results depend on the formula and the parameter values alone.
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
    def stable_id(self) -> str | None:
        """Return the formula's `Formula.stable_id`, or None for a formula without one.

        The id links data to the formula across releases, because it stays the same when the formula's number changes.
        It is internal: don't display it to a reader.
        """
        return self._formula.stable_id

    @property
    def category(self) -> FormulaCategory:
        """Return the category that holds the formula."""
        return FormulaRegistry.category_of(self._formula)

    @property
    def publication(self) -> Publication | None:
        """Return the formula's publication, or None for a formula that no publication gives."""
        return FormulaRegistry.publication_of(self._formula)

    @property
    def location_in_publication(self) -> str | None:
        """Return where the formula appears in its publication, or None for a formula that no publication gives."""
        return self._presentation.location_in_publication

    # --------------------------------------------------------------------------
    #  LaTeX and texts
    # --------------------------------------------------------------------------
    @property
    def param_descriptions(self) -> tuple[ParamDescription, ...]:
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
            ValueError: If `param_values` does not hold 1 value per parameter, or if a value has no spelling in LaTeX
                (`ParamNotation.spell_value_in_latex`).
        """
        return self._presentation.latex_with_values(param_values)

    @property
    def summary(self) -> str:
        """Return the formula's summary."""
        return self._presentation.rendered_summary

    @property
    def notes(self) -> tuple[str, ...]:
        """Return the formula's notes, each a paragraph for a reader, with those of its shared functions last."""
        return self._presentation.rendered_notes

    @property
    def used_shared_function_presentations(self) -> tuple[SharedFunctionPresentation, ...]:
        """Return the presentations of the shared functions that the formula's math uses, directly or through others.

        The order is that of `FormulaPresentation.used_shared_function_presentations`.
        """
        return self._presentation.used_shared_function_presentations

    @property
    def param_conditions(self) -> tuple[str, ...]:
        """Return the conditions on the formula's parameters, 1 text per independent condition."""
        return self._presentation.rendered_param_conditions

    @property
    def recipe_descriptions(self) -> tuple[RecipeDescription, ...]:
        """Return what a reader sees of each recipe of the formula, in the order of `Formula.recipes`."""
        return tuple(
            RecipeDescription.from_recipe(recipe, render_text=self._presentation.render_text_with_symbols)
            for recipe in self._formula.recipes()
        )

    # --------------------------------------------------------------------------
    #  Effect of c
    # --------------------------------------------------------------------------
    @property
    def effect_of_c(self) -> EffectOfC:
        """Return the way in which the formula applies ``c``, as the formula's presentation declares it.

        The object's class tells the way, and its `sentence` describes the way to a reader. A `ShiftsXOrY` has a shift
        of None along an axis that ``c`` does not shift the function along.
        """
        return self._presentation.effect_of_c

    def compute_curve_shifts_per_unit_of_c(self, param_values: tuple[float, ...]) -> CurveShiftsPerUnitOfC | None:
        """Return how far the curve of 1 parameter tuple moves per unit of ``c``, or None where no shifts are declared.

        The result follows from the declared effect of ``c`` and the parameter values alone, without an evaluation of
        f; `CurveShiftsPerUnitOfC` states what the shifts mean.

        Args:
            param_values: The parameter values, in the order of `Formula.param_names`.
        """
        return self._presentation.compute_curve_shifts_per_unit_of_c(param_values)
