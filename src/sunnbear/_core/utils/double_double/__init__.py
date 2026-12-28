"""This package holds double-double arithmetic: numbers held as the unevaluated sum of 2 float64 values.

A double-double carries about 106 significant bits, twice those of a float64, at a cost of a few to some tens of
float64 operations per double-double operation.

A special function needs double-double arithmetic where its value is a sum whose terms cancel, such as next to a zero:
there, float64 leaves too few correct digits.

The package holds:

- `DoubleDouble`, the type of a double-double, and `DD_PI` and `DD_TWO_PI`, pi and 2*pi as double-doubles;
- `error_free_transformations`: the exact sum and product of 2 float64 values;
- `arithmetic`: the sum, difference, product and quotient of double-doubles;
- `complex_double_double`: complex numbers of double-doubles, their product and reciprocal;
- `elementary_functions`: the elementary functions of a double-double;
- `cosine_and_sine`: the cosine and the sine of a double-double angle, as float64 values;
- `power_series`: truncated power series whose low-order coefficients are double-doubles, and their evaluation.

numba compiles every module-level function of the package, and none with `fastmath`, because the error-free
transformations depend on each float64 operation being rounded as IEEE 754 prescribes and in the order written.

`fastmath` lets LLVM reorder and contract those operations, so that the error-free transformations would no longer
compute the exact rounding errors. For the same reason, no function is compiled with ``inline="always"``, which would
give its operations the `fastmath` setting of the caller.
"""

from .arithmetic import dd_add, dd_add_float, dd_div, dd_div_float, dd_mul, dd_mul_float, dd_sub, dd_sub_float
from .complex_double_double import ComplexDoubleDouble, cdd_mul, cdd_reciprocal
from .cosine_and_sine import cosine_and_sine_of_double_double
from .double_double import DD_PI, DD_TWO_PI, DoubleDouble
from .elementary_functions import dd_exp, dd_log, dd_power, dd_sin_pi, dd_sqrt, dd_times_exp
from .error_free_transformations import fast_two_sum, two_product, two_sum
from .power_series import PowerSeries, evaluate_power_series

__all__ = [
    "DD_PI",
    "DD_TWO_PI",
    "ComplexDoubleDouble",
    "DoubleDouble",
    "PowerSeries",
    "cdd_mul",
    "cdd_reciprocal",
    "cosine_and_sine_of_double_double",
    "dd_add",
    "dd_add_float",
    "dd_div",
    "dd_div_float",
    "dd_exp",
    "dd_log",
    "dd_mul",
    "dd_mul_float",
    "dd_power",
    "dd_sin_pi",
    "dd_sqrt",
    "dd_sub",
    "dd_sub_float",
    "dd_times_exp",
    "evaluate_power_series",
    "fast_two_sum",
    "two_product",
    "two_sum",
]
