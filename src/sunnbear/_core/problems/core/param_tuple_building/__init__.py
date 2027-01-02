"""This package selects the combinations of a recipe that a formula may turn into parameter tuples.

A recipe only describes combinations of parameter values. Its `n_tuples` is the number of combinations to
keep among those that the formula accepts, or None to keep all of them. `ParamTupleBuilder` selects the combinations:

- **without an `n_tuples`**, it selects every combination that the formula accepts;
- **with an `n_tuples`**, it lets the library max-div pick an evenly spread subset of that size from the combinations
  that the formula accepts.

The other modules pick the subset:

- `ParamTuplePool`, in `param_tuple_pool`, holds the valid combinations to pick from.
- `ParamTuplePoolSettings`, in `param_tuple_pool_settings`, holds the settings for finding these combinations.
- `ParamTupleSubsetProblem`, in `param_tuple_subset_problem`, defines which subset of a pool is best.
- `ParamTupleSubsetSelector`, in `param_tuple_subset_selector`, lets max-div solve that problem.

This package only computes: it imports nothing from the package `precomputed_param_tuples`, which stores the computed
tuples of the shipped formulas. Nor does it import from the modules beside it, such as `formula`, so a
`ParamTupleBuilder` takes the formula's check as a function, and not the formula itself.
"""

from .param_tuple_builder import ParamTupleBuilder
from .param_tuple_pool import ParamTuplePool
from .param_tuple_pool_settings import ParamTuplePoolSettings
from .param_tuple_subset_problem import ParamTupleSubsetProblem
from .param_tuple_subset_selector import ParamTupleSubsetSelector
