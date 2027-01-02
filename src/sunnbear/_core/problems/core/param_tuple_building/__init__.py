"""This package builds the valid parameter tuples of a formula from its recipes.

A recipe only describes combinations of parameter values. Its `n_tuples` is the size of the subset of them to use, or
None to use all of them. `ParamTupleBuilder` turns the combinations into parameter tuples:

- **without an `n_tuples`**, it keeps every combination that the formula accepts;
- **with an `n_tuples`**, it first reduces the combinations to an evenly spread subset of that size, and then keeps
  those that the formula accepts.

The other modules pick the subset, or store and find it:

- `GridSubsetSelector`, in `grid_subset_selector`, picks the subset with the library max-div.
- `PrecomputedParamTuples`, in `precomputed_param_tuples`, holds the stored subset of 1 recipe. The same module has the
  functions that read and write the file of these subsets.
- `PrecomputedParamTuplesRegistry`, in `precomputed_param_tuples_registry`, finds the stored subset of a recipe.

This package imports from the package `params` beside it, and not from the modules beside it, such as `formula`. That is
why a `ParamTupleBuilder` takes what it needs of a formula as separate values, and not the formula itself.
"""

from .param_tuple_builder import ParamTupleBuilder
from .precomputed_param_tuples import (
    PrecomputedParamTuples,
    find_precomputed_param_tuples,
    load_precomputed_param_tuples,
    write_precomputed_param_tuples,
)
from .precomputed_param_tuples_registry import PrecomputedParamTuplesRegistry
