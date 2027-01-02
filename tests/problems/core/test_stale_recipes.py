"""`find_stale_recipes` finds the recipes whose stored tuples are missing or come from another pool."""

import os

import pytest

from sunnbear._core.problems.core import ParamAxis, ParamProductGrid
from sunnbear._core.problems.core.param_tuple_building import ParamTupleBuilder
from sunnbear._core.problems.core.precomputed_param_tuples import PrecomputedParamTuples, PrecomputedParamTuplesEntry
from sunnbear._core.problems.core.stale_recipes import find_stale_recipes
from tests.problems.helpers.example_formulas import ExampleOddPower


def test_recipes_without_an_entry_or_with_another_pool_are_stale(monkeypatch):
    """A recipe is stale if it has no entry, or if its pool has another hash than the entry, and max-div never runs. A
    recipe without an `n_tuples` is never stale."""
    # --- arrange ----------------------
    fresh_recipe, recipe_with_other_pool, missing_recipe = (
        ParamProductGrid(axes=(ParamAxis("p1", 1.0, last_value, 1.0),), n_tuples=2) for last_value in (5.0, 7.0, 9.0)
    )
    recipe_without_subset = ParamProductGrid(axes=(ParamAxis("p1", 1.0, 5.0, 1.0),))
    monkeypatch.setattr(ExampleOddPower, "stable_id", "oddpower")
    monkeypatch.setattr(
        ExampleOddPower,
        "recipes",
        lambda _self: (missing_recipe, fresh_recipe, recipe_without_subset, recipe_with_other_pool),
    )
    monkeypatch.setattr(ParamTupleBuilder, "select_combination_indices", lambda *_: pytest.fail("max-div ran"))
    monkeypatch.setattr(os, "cpu_count", lambda: 1)  # with 1 worker, the pools are built in this process
    formula = ExampleOddPower()
    pool_hash_of_fresh_recipe = formula.param_tuple_builder.build_pool(fresh_recipe).compute_hash()
    precomputed_param_tuples = PrecomputedParamTuples(
        entries=tuple(
            PrecomputedParamTuplesEntry.from_recipe(
                recipe, formula_stable_id="oddpower", pool_hash=pool_hash_of_fresh_recipe, combination_indices=(0, 2)
            )
            for recipe in (fresh_recipe, recipe_with_other_pool)
        )
    )

    # --- act --------------------------
    stale_recipes = find_stale_recipes([formula], precomputed_param_tuples)

    # --- assert -----------------------
    assert stale_recipes == [(formula, missing_recipe), (formula, recipe_with_other_pool)]
