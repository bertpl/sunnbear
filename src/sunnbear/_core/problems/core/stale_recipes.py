"""`find_stale_recipes` finds the recipes whose precomputed parameter tuples don't fit the formulas anymore.

This module lies outside the packages of `ParamTupleBuilder` and `PrecomputedParamTuples`, because it needs both
classes, and these 2 packages don't import each other. It compares the pools that a `ParamTupleBuilder` builds with the
pool hashes that `PrecomputedParamTuples` stores.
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
    """Return the recipes with an `n_tuples` whose stored tuples are missing, or were picked from a pool that changed.

    The pool of a recipe (`ParamTuplePool`) holds the valid combinations from which the library max-div picks the
    tuples. It changes with the conditions on the formula's parameters, and with how `ParamTuplePool` finds the
    combinations.

    Where the pool and the recipe are the same, max-div would pick the same tuples again. The exception is a change to
    the selection itself, such as another number of iterations, which this function does not detect.

    The function builds the pools in worker processes, 1 per logical CPU, and never runs max-div. For the shipped
    formulas, this takes about half a minute on 14 CPUs.
    """
    formula_recipe_pairs = [
        (formula, recipe) for formula in formulas for recipe in formula.recipes() if recipe.n_tuples is not None
    ]
    entries = [precomputed_param_tuples.find(formula.stable_id, recipe) for formula, recipe in formula_recipe_pairs]
    tasks = {
        i: _ParamTuplePoolHashTask(formula=formula, recipe=recipe)
        for i, ((formula, recipe), entry) in enumerate(zip(formula_recipe_pairs, entries, strict=True))
        if entry is not None
    }
    with WorkerPool(n_workers=None) as worker_pool:
        current_pool_hashes = dict(worker_pool.run(tasks))
    return [
        pair
        for i, (pair, entry) in enumerate(zip(formula_recipe_pairs, entries, strict=True))
        if entry is None or entry.pool_hash != current_pool_hashes[i]
    ]


# ==================================================================================================
#  Helpers
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class _ParamTuplePoolHashTask:
    """`_ParamTuplePoolHashTask` computes the hash of a recipe's present `ParamTuplePool`, in a worker process."""

    formula: Formula
    recipe: ParamRecipe

    def run(self) -> str:
        """Return the hash of the recipe's present pool."""
        return self.formula.param_tuple_builder.build_pool(self.recipe).compute_hash()
