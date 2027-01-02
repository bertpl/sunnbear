"""This package holds everything about parameter values: their notations, the recipes that combine them, and validity.

- `ParamNotation`, in `param_values`, is a way to write a parameter value, such as a decimal or a power of 2. It builds
  a value from a number, such as the exponent, and writes a value as text. `deduplicate_param_tuples`, in the same
  module, removes near-duplicate parameter tuples.
- `ParamAxis`, in `param_axis`, sweeps 1 parameter over a grid of values. `ParamRounding`, in the same module, rounds
  the values of an axis.
- `ParamRecipe`, in `recipes`, is the base class of the recipes, which describe combinations of parameter values: they
  combine axes, or list the combinations.
- `ParamTupleValidity`, in `param_tuple_validity`, says whether a formula accepts a parameter tuple.

This package imports nothing from the modules and packages beside it, which import from this package.
"""

from .param_axis import ParamAxis, ParamRounding
from .param_tuple_validity import ParamConditionsEnum, ParamTupleValidity
from .param_values import (
    CANONICAL_DIGITS,
    DEDUP_DIGITS,
    ParamNotation,
    deduplicate_param_tuples,
)
from .recipes import (
    ParamCoupledGrid,
    ParamGrid,
    ParamProductGrid,
    ParamRecipe,
    ParamTable,
)
