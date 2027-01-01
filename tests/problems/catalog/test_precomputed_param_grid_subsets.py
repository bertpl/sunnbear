"""The file with the precomputed tuples holds the tuples of every shipped `ParamSubsetGrid`, and no others."""

from sunnbear._core.problems.catalog import PRECOMPUTED_PARAM_GRID_SUBSETS_PATH
from sunnbear._core.problems.core import FormulaRegistry, ParamSubsetGrid
from sunnbear._core.problems.core.params import load_precomputed_param_grid_subsets
from sunnbear._core.utils.class_origin import is_sunnbear_module


def test_precomputed_param_grid_subsets_are_those_of_the_shipped_recipes():
    """The file holds 1 subset for each `ParamGridSubsetSpec` of the shipped recipes, and no others."""
    # --- arrange ----------------------
    expected = {
        recipe.subset_spec
        for formula in FormulaRegistry.formulas()
        if is_sunnbear_module(type(formula).__module__)
        for recipe in formula.recipes()
        if isinstance(recipe, ParamSubsetGrid)
    }

    # --- act --------------------------
    subsets = load_precomputed_param_grid_subsets(PRECOMPUTED_PARAM_GRID_SUBSETS_PATH)

    # --- assert -----------------------
    assert {subset.subset_spec for subset in subsets} == expected, "Run `make precomputed-data`."
    assert len(subsets) == len(expected)
