"""The precomputed tuples are those of every shipped recipe with an `n_tuples`, and no others."""

import numpy as np
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.param_tuple_building import ParamTupleSubsetProblem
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


@pytest.mark.slow_test
@pytest.mark.parametrize("formula", _FORMULAS_WITH_SUBSETS, ids=lambda formula: formula.format_number(formula.number))
def test_the_precomputed_tuples_come_from_the_present_pool_and_meet_every_constraint(formula):
    """The stored tuples of each recipe were picked from the pool that the formula's check gives now, and they meet
    every constraint of `ParamTupleSubsetProblem`."""
    for recipe in formula.recipes():
        if recipe.n_tuples is not None:
            # --- arrange --------------
            pool = formula.param_tuple_builder.build_pool(recipe)
            entry = PrecomputedParamTuplesStore.load().find(formula.stable_id, recipe)

            # --- act / assert ---------
            assert entry.pool_hash == pool.compute_hash(), "Run `make precomputed-data`."
            picked_rows = set(np.flatnonzero(np.isin(pool.combination_indices, entry.combination_indices)).tolist())
            assert len(picked_rows) == recipe.n_tuples
            for constraint in ParamTupleSubsetProblem(pool=pool, n_tuples=recipe.n_tuples).constraints():
                assert len(picked_rows & constraint.int_set) >= constraint.min_count
