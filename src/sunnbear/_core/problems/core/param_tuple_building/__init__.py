"""This package selects the combinations of a formula's recipes from which the formula takes its parameter tuples.

A recipe only describes combinations of parameter values. Its `n_tuples` is the size of the subset of them to use, or
None to use all of them. `ParamTupleBuilder` selects these combinations:

- **without an `n_tuples`**, every combination that the formula accepts;
- **with an `n_tuples`**, an evenly spread subset of that size, which `GridSubsetSelector`, in `grid_subset_selector`,
  picks with the library max-div. The subset can hold combinations that the formula rejects, which
  `Formula.build_param_tuples` leaves out.

This package only computes: it imports nothing from the package `precomputed_param_tuples`, which stores the computed
tuples of the shipped formulas. Nor does it import from the modules beside it, such as `formula`, so a
`ParamTupleBuilder` takes the formula's check as a function, and not the formula itself.
"""

from .param_tuple_builder import ParamTupleBuilder
