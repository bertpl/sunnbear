"""`RecipeDescription` holds what a reader sees of 1 recipe, and `ParamAxisDescription` holds it of 1 axis of a grid."""

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

from sunnbear._core.problems.core import (
    ParamAxis,
    ParamCoupledGrid,
    ParamGrid,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTable,
)


# ==================================================================================================
#  RecipeDescription
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class RecipeDescription:
    """`RecipeDescription` holds what a reader sees of 1 recipe of a formula.

    Attributes:
        recipe: The recipe itself, which gives its parameter tuples.
        kind: How the recipe builds its parameter tuples.
        summary: The recipe's summary, rendered with the symbols of the formula's parameters, or None for a recipe
            without a summary.
        axis_descriptions: The description of each axis of a grid recipe, in order; empty for a table.
        subset_summary: The sentence on the subset that a `ParamSubsetGrid` takes of its grid, as
            `ParamSubsetGrid.subset_summary` builds it; None for every other kind.
    """

    recipe: ParamRecipe
    kind: "RecipeKind"
    summary: str | None
    axis_descriptions: tuple["ParamAxisDescription", ...]
    subset_summary: str | None

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_recipe(cls, recipe: ParamRecipe, *, render_text: Callable[[str], str]) -> "RecipeDescription":
        """Return the description of `recipe`.

        Args:
            recipe: The recipe to describe.
            render_text: The function that replaces each parameter placeholder in the recipe's summary with the
                parameter's symbol, such as `FormulaPresentation.render_text_with_symbols`.

        Raises:
            ValueError: If the class of `recipe` is not exactly 1 of sunnbear's concrete recipe classes; a subclass of
                one raises too.
        """
        if recipe.summary is None:
            summary = None
        else:
            summary = render_text(recipe.summary)
        if isinstance(recipe, ParamGrid):
            axis_descriptions = tuple(ParamAxisDescription.from_axis(axis) for axis in recipe.axes)
        else:
            axis_descriptions = ()
        if isinstance(recipe, ParamSubsetGrid):
            subset_summary = recipe.subset_summary
        else:
            subset_summary = None
        return cls(
            recipe=recipe,
            kind=RecipeKind.of(recipe),
            summary=summary,
            axis_descriptions=axis_descriptions,
            subset_summary=subset_summary,
        )


# ==================================================================================================
#  ParamAxisDescription
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ParamAxisDescription:
    """`ParamAxisDescription` holds what a reader sees of 1 axis of a grid recipe.

    Attributes:
        param_name: The name of the axis's parameter.
        values: The axis's values, in order.
        is_logarithmic: Whether the values lie on a logarithmic scale.
        values_label: A short text for a reader that gives the axis's values, as `ParamAxis.values_label` builds it.
        values_summary: A sentence for a reader that gives the axis's values with their step and rounding, as
            `ParamAxis.values_summary` builds it.
    """

    param_name: str
    values: tuple[float, ...]
    is_logarithmic: bool
    values_label: str
    values_summary: str

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_axis(cls, axis: ParamAxis) -> "ParamAxisDescription":
        """Return the description of `axis`, with the axis's texts."""
        return cls(
            param_name=axis.param_name,
            values=axis.values(),
            is_logarithmic=axis.is_logarithmic,
            values_label=axis.values_label,
            values_summary=axis.values_summary,
        )


# ==================================================================================================
#  RecipeKind
# ==================================================================================================
class RecipeKind(StrEnum):
    """`RecipeKind` names how a recipe builds its parameter tuples, with 1 member per concrete recipe class."""

    PRODUCT_GRID = "product_grid"
    COUPLED_GRID = "coupled_grid"
    SUBSET_GRID = "subset_grid"
    TABLE = "table"

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def of(cls, recipe: ParamRecipe) -> "RecipeKind":
        """Return the kind of `recipe`, by its class.

        Raises:
            ValueError: If the class of `recipe` is not exactly 1 of sunnbear's concrete recipe classes; a subclass of
                one raises too.
        """
        kind = _KIND_BY_RECIPE_CLS.get(type(recipe))
        if kind is None:
            raise ValueError(f"No recipe kind for a recipe of the class {type(recipe).__name__}.")
        else:
            return kind


# `RecipeKind.of` reads this mapping; a test checks that its keys are exactly the concrete recipe classes.
_KIND_BY_RECIPE_CLS: dict[type[ParamRecipe], RecipeKind] = {
    ParamProductGrid: RecipeKind.PRODUCT_GRID,
    ParamCoupledGrid: RecipeKind.COUPLED_GRID,
    ParamSubsetGrid: RecipeKind.SUBSET_GRID,
    ParamTable: RecipeKind.TABLE,
}
