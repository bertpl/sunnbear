"""This package holds double-double arithmetic: numbers held as the unevaluated sum of 2 float64 values.

A double-double carries about 106 significant bits, twice those of a float64, at a cost of a few to some tens of
float64 operations per operation. A special function needs it where its value is a sum that cancels, such as next to a
zero, and float64 would lose the digits that the cancellation leaves.

The package holds:

- `DoubleDouble`, the type of a double-double;
- `error_free_transformations`: the exact sum and product of 2 float64 values;
- `arithmetic`: the sum, difference, product and quotient of double-doubles;
- `elementary_functions`: the square root, the exponential, the natural logarithm and ``sin(pi*x)`` of a double-double.

numba compiles every function of the package, and none with `fastmath`: the error-free transformations depend on each
float64 operation being rounded as IEEE 754 prescribes and in the order written, and `fastmath` lets LLVM reorder and
contract them, which loses the rounding errors that they compute.
"""

from .arithmetic import dd_add, dd_add_float, dd_div, dd_div_float, dd_mul, dd_mul_float, dd_sub, dd_sub_float
from .double_double import DoubleDouble
from .elementary_functions import dd_exp, dd_log, dd_sin_pi, dd_sqrt
from .error_free_transformations import fast_two_sum, two_product, two_sum

__all__ = [
    "DoubleDouble",
    "dd_add",
    "dd_add_float",
    "dd_div",
    "dd_div_float",
    "dd_exp",
    "dd_log",
    "dd_mul",
    "dd_mul_float",
    "dd_sin_pi",
    "dd_sqrt",
    "dd_sub",
    "dd_sub_float",
    "fast_two_sum",
    "two_product",
    "two_sum",
]
