"""The precomputed tuples are valid, and are those of every shipped recipe with an `n_tuples`, and no others."""

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.precomputed_param_tuples import PrecomputedParamTuplesStore
from sunnbear._core.utils.class_origin import is_sunnbear_module

_FORMULAS_WITH_SUBSETS = [
    formula
    for formula in FormulaRegistry.formulas()
    if is_sunnbear_module(type(formula).__module__) and any(r.n_tuples is not None for r in formula.recipes())
]


def test_the_precomputed_tuples_are_those_of_the_shipped_recipes():
    """There is 1 entry for each shipped recipe with an `n_tuples`, with that many indices, and there are no others."""
    # --- arrange ----------------------
    precomputed_param_tuples = PrecomputedParamTuplesStore.load()
    pairs_of_stable_id_and_recipe = [
        (formula.stable_id, recipe)
        for formula in _FORMULAS_WITH_SUBSETS
        for recipe in formula.recipes()
        if recipe.n_tuples is not None
    ]

    # --- act / assert -----------------
    for stable_id, recipe in pairs_of_stable_id_and_recipe:
        entry = precomputed_param_tuples.find(stable_id, recipe)
        assert entry is not None, f"{stable_id}, {recipe}: run `make precomputed-data`."
        assert len(set(entry.combination_indices)) == recipe.n_tuples
    assert len(precomputed_param_tuples.entries) == len(pairs_of_stable_id_and_recipe), "Run `make precomputed-data`."


@pytest.mark.parametrize("formula", _FORMULAS_WITH_SUBSETS, ids=lambda formula: formula.format_number(formula.number))
def test_every_precomputed_tuple_is_valid(formula):
    """Each stored tuple meets the formula's conditions, on every platform.

    `Formula.build_param_tuples` leaves out a stored tuple that is not valid, without a message. So if a condition gave
    a different result on one platform, that platform would silently lose the tuple.
    """
    # --- act / assert -----------------
    for recipe in formula.recipes():
        if recipe.n_tuples is not None:
            for index in PrecomputedParamTuplesStore.load().find(formula.stable_id, recipe).combination_indices:
                combination = recipe.combination_at(index)
                assert formula.check_param_tuple_validity(*combination), combination
