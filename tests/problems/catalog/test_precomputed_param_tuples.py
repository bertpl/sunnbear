"""The file with the precomputed tuples holds the tuples of every shipped recipe with an `n_tuples`, and no others."""

from sunnbear._core.problems.catalog import PRECOMPUTED_PARAM_TUPLES_PATH
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.param_tuple_building import (
    find_precomputed_param_tuples,
    load_precomputed_param_tuples,
)
from sunnbear._core.utils.class_origin import is_sunnbear_module


def test_the_precomputed_tuples_are_those_of_the_shipped_recipes():
    """The file holds 1 entry for each shipped recipe with an `n_tuples`, with that many indices, and no others."""
    # --- arrange ----------------------
    precomputed_param_tuples = load_precomputed_param_tuples(PRECOMPUTED_PARAM_TUPLES_PATH)
    pairs_of_stable_id_and_recipe = [
        (formula.stable_id, recipe)
        for formula in FormulaRegistry.formulas()
        if is_sunnbear_module(type(formula).__module__)
        for recipe in formula.recipes()
        if recipe.n_tuples is not None
    ]

    # --- act / assert -----------------
    for stable_id, recipe in pairs_of_stable_id_and_recipe:
        param_tuples = find_precomputed_param_tuples(
            precomputed_param_tuples, formula_stable_id=stable_id, recipe=recipe
        )
        assert param_tuples is not None, f"{stable_id}, {recipe}: run `make precomputed-data`."
        assert len(set(param_tuples.combination_indices)) == recipe.n_tuples
    assert len(precomputed_param_tuples) == len(pairs_of_stable_id_and_recipe), "Run `make precomputed-data`."
