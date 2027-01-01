"""This package holds everything about parameter values: their notations, the recipes that build them, and validity.

- `ParamNotation` maps a continuous argument to a parameter value, and spells a value, in `param_values`.
  `deduplicate_param_tuples`, in the same module, removes near-duplicate parameter tuples.
- `ParamAxis` sweeps 1 parameter over a grid of values, and `ParamRounding` rounds the values of an axis, in
  `param_axis`.
- `ParamRecipe` is the base class of the recipes, which combine axes into parameter tuples, or list the tuples, in
  `recipes`.
- `GridSubsetSelector` picks the evenly spread subset of a `ParamSubsetGrid` with max-div, in `grid_subset_selector`.
- `PrecomputedParamGridSubset` holds the tuples of such a subset that max-div picked before, in
  `precomputed_param_grid_subsets`, with the functions that read and write the file of these subsets.
  `PrecomputedParamGridSubsetRegistry` finds a precomputed subset by its `ParamGridSubsetSpec`.
- `ParamTupleValidity` says whether a formula accepts a parameter tuple, in `param_tuple_validity`.

This package imports nothing from the modules beside it, which import from this package.
"""

from .param_axis import ParamAxis, ParamRounding
from .param_grid_subset_spec import ParamGridSubsetSpec
from .param_tuple_validity import ParamConditionsEnum, ParamTupleValidity
from .param_values import (
    CANONICAL_DIGITS,
    DEDUP_DIGITS,
    ParamNotation,
    deduplicate_param_tuples,
)
from .precomputed_param_grid_subset_registry import PrecomputedParamGridSubsetRegistry
from .precomputed_param_grid_subsets import (
    PrecomputedParamGridSubset,
    load_precomputed_param_grid_subsets,
    write_precomputed_param_grid_subsets,
)
from .recipes import (
    ParamCoupledGrid,
    ParamGrid,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTable,
)
