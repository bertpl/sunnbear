"""`find_stale_recipes` finds the recipes whose precomputed parameter tuples don't fit the formulas any more.

This module stands beside `formula`, because it compares both sides that a formula uses: what a `ParamTupleBuilder`
computes, and what `PrecomputedParamTuples` stores. Neither side has to know what "stale" means.
"""

from collections.abc import Iterable
from dataclasses import dataclass

from sunnbear._core.utils.worker_pool import WorkerPool

from .formula import Formula
from .params import ParamRecipe
from .precomputed_param_tuples import PrecomputedParamTuples


# ==================================================================================================
#  find_stale_recipes
# ==================================================================================================
def find_stale_recipes(
    formulas: Iterable[Formula], precomputed_param_tuples: PrecomputedParamTuples
) -> list[tuple[Formula, ParamRecipe]]:
    """Return the recipes with an `n_tuples` whose stored tuples are missing, or come from another pool than now.

    The pool of a recipe changes with the conditions on the formula's parameters, and with how `ParamTuplePool` finds
    the valid combinations. max-div sees only the pool, so it would select the same tuples again for every other recipe,
    unless the selection itself changed, which this function does not notice.

    The function builds the pools in worker processes, 1 per logical CPU, and never runs max-div. For the shipped
    formulas, this takes about half a minute on 14 CPUs.
    """
    formula_recipe_pairs = [
        (formula, recipe) for formula in formulas for recipe in formula.recipes() if recipe.n_tuples is not None
    ]
    entries = [precomputed_param_tuples.find(formula.stable_id, recipe) for formula, recipe in formula_recipe_pairs]
    tasks = {
        i: _PoolHashTask(formula=formula, recipe=recipe)
        for i, ((formula, recipe), entry) in enumerate(zip(formula_recipe_pairs, entries, strict=True))
        if entry is not None
    }
    with WorkerPool(n_workers=None) as worker_pool:
        present_hashes = dict(worker_pool.run(tasks))
    return [
        pair
        for i, (pair, entry) in enumerate(zip(formula_recipe_pairs, entries, strict=True))
        if entry is None or entry.pool_hash != present_hashes[i]
    ]


# ==================================================================================================
#  Helpers
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class _PoolHashTask:
    """`_PoolHashTask` computes the hash of a recipe's present pool, in a worker process."""

    formula: Formula
    recipe: ParamRecipe

    def run(self) -> str:
        """Return the hash of the pool from which max-div would now pick the recipe's subset."""
        return self.formula.param_tuple_builder.build_pool(self.recipe).compute_hash()
