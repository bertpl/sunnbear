"""This category holds quantile functions, the inverses of the CDFs of probability distributions.

A quantile function is defined between 0 and 1, and increases over that whole domain.

The quantile functions of this category can be steep at both ends of the interval at once, because many of them have a
pole or a vertical tangent at 0 and at 1. In between, they are close to a line or flat.

Each formula subtracts the mean of the function's values at the 2 bounds, so that at ``c = 0`` its values at the bounds
are opposite and the function has 1 root. ``c`` adds to the function value, because a shift of ``x`` would move an end
of the domain into the interval.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_tukey_lambda_quantile_function,
    f02_probit_function,
    f03_gumbel_quantile_function,
    f04_logit_function,
    f05_generalized_extreme_value_quantile_function,
)


class QuantileFunctions(FormulaCategory):
    """`QuantileFunctions` is the category of the quantile functions of probability distributions."""

    number = (2, 10)
    name = "Quantile functions"
    description = (
        "Quantile functions, the inverses of the cumulative distribution functions of probability distributions. They "
        "are defined between 0 and 1, and most of them get steeper and steeper toward both ends, where they have a "
        "pole or a vertical tangent."
    )
