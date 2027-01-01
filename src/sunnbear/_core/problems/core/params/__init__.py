"""This package holds everything about parameter values: their notations, the recipes that build them, and validity.

- `ParamNotation`, in `param_values`, is a way to write a parameter value, such as a decimal or a power of 2. It builds
  a value from a number, such as the exponent, and writes a value as text. `deduplicate_param_tuples`, in the same
  module, removes near-duplicate parameter tuples.
- `ParamAxis`, in `param_axis`, sweeps 1 parameter over a grid of values. `ParamRounding`, in the same module, rounds
  the values of an axis.
- `ParamRecipe`, in `recipes`, is the base class of the recipes, which combine axes into parameter tuples, or list the
  tuples.
- `GridSubsetSelector`, in `grid_subset_selector`, picks the evenly spread subset of a `ParamSubsetGrid` with max-div.
- `PrecomputedParamGridSubset`, in `precomputed_param_grid_subsets`, holds the stored tuples of such a subset. The same
  module has the functions that read and write the file of these subsets.
- `PrecomputedParamGridSubsetRegistry`, in `precomputed_param_grid_subset_registry`, finds a precomputed subset by its
  `ParamGridSubsetSpec`, which holds the axes of the grid and the number of tuples.
- `ParamTupleValidity`, in `param_tuple_validity`, says whether a formula accepts a parameter tuple.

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
