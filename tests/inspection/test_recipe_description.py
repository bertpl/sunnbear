"""`RecipeDescription` holds what a reader sees of a recipe, with a `RecipeKind` per concrete recipe class."""

import inspect

import pytest

import sunnbear._core.problems.core as problems_core
from sunnbear._core.inspection import ParamAxisDescription, RecipeDescription, RecipeKind
from sunnbear._core.inspection.recipe_description import _KIND_BY_RECIPE_CLS
from sunnbear._core.problems.core import (
    ParamAxis,
    ParamCoupledGrid,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTable,
)

_AXES = (ParamAxis("m", 0.0, 10.0, 1.0), ParamAxis("b", 0.0, 10.0, 1.0, ParamNotation.POW10))


def test_every_concrete_recipe_class_has_a_kind():
    """The recipe classes with a kind are exactly the concrete recipe classes, each with a kind of its own."""
    # --- arrange ----------------------
    concrete_recipe_classes = {
        member
        for _, member in inspect.getmembers(problems_core, inspect.isclass)
        if issubclass(member, ParamRecipe) and not inspect.isabstract(member)
    }

    # --- act / assert -----------------
    assert set(_KIND_BY_RECIPE_CLS) == concrete_recipe_classes
    assert set(_KIND_BY_RECIPE_CLS.values()) == set(RecipeKind)


def test_a_recipe_of_an_unknown_class_has_no_kind():
    """`RecipeKind.of` raises `ValueError` for a recipe whose class is not a recipe class of sunnbear."""

    # --- arrange ----------------------
    class OwnTable(ParamTable):
        """`OwnTable` is a recipe class defined outside sunnbear."""

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="No recipe kind"):
        RecipeKind.of(OwnTable(names=("m",), rows=((1.0,),)))


@pytest.mark.parametrize(
    "recipe, kind, n_axes, has_subset_summary",
    [
        (ParamProductGrid(axes=_AXES, summary=r"All pairs of $\param{m}$."), RecipeKind.PRODUCT_GRID, 2, False),
        (ParamCoupledGrid(axes=_AXES, summary=r"The pairs of $\param{m}$."), RecipeKind.COUPLED_GRID, 2, False),
        (ParamSubsetGrid(axes=_AXES, n_tuples=30, summary=r"Some of $\param{m}$."), RecipeKind.SUBSET_GRID, 2, True),
        (
            ParamTable(names=("m", "b"), rows=((1.0, 2.0),), summary=r"1 row of $\param{m}$."),
            RecipeKind.TABLE,
            0,
            False,
        ),
    ],
)
def test_description_holds_the_recipe_s_kind_summary_and_axes(recipe, kind, n_axes, has_subset_summary):
    """A description holds its recipe, and the recipe's kind, rendered summary, axes where the recipe is a grid, and
    subset summary only for a `ParamSubsetGrid`."""
    # --- act --------------------------
    description = RecipeDescription.from_recipe(recipe, render_text=lambda text: text.replace(r"\param{m}", "M"))

    # --- assert -----------------------
    assert description.recipe is recipe
    assert description.kind is kind
    assert description.summary.endswith("$M$.")
    assert len(description.axis_descriptions) == n_axes
    assert (description.subset_summary is not None) == has_subset_summary


def test_axis_description_holds_the_axis_s_values_and_texts():
    """An axis's description holds its parameter name, its values, its scale, and the axis's texts."""
    # --- arrange ----------------------
    axis = _AXES[1]

    # --- act / assert -----------------
    assert ParamAxisDescription.from_axis(axis) == ParamAxisDescription(
        param_name="b",
        values=axis.values(),
        is_logarithmic=True,
        values_label=axis.values_label,
        values_summary=axis.values_summary,
    )
