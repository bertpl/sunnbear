"""This module holds the data for comparing the quantile functions with mpmath."""

import functools

import mpmath

from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.utils.math_functions.distributions.mpmath_quantiles import mpmath_generalized_extreme_value_quantile


# ==================================================================================================
#  Quantile functions
# ==================================================================================================
def mpmath_tukey_lambda_quantile(p, lambda_):
    """Return the quantile of Tukey's lambda distribution at the probability `p`."""
    return (p**lambda_ - (1 - p) ** lambda_) / mpmath.mpf(lambda_)


def mpmath_normal_quantile(p):
    """Return the normal quantile at the probability `p`: the ``y`` at which the logarithm of mpmath's normal CDF equals
    ``log(p)``."""
    if p > 0.5:
        return -mpmath_normal_quantile(1 - p)
    else:
        # Phi(y) <= exp(-y^2/2)/2 for y <= 0, so the quantile lies at or above `start`.
        start = -mpmath.sqrt(-2 * mpmath.log(2 * p))
        return mpmath.findroot(lambda y: mpmath.log(mpmath.ncdf(y)) - mpmath.log(p), (start, start + 0.5))


def mpmath_gumbel_quantile(p):
    """Return the quantile of the Gumbel distribution at the probability `p`."""
    return -mpmath.log(-mpmath.log(p))


def mpmath_logit(p):
    """Return the logit of the probability `p`."""
    return mpmath.log(p / (1 - p))


# MPMATH_QUANTILE_FUNCTIONS maps each formula number to the formula's quantile function in mpmath.
MPMATH_QUANTILE_FUNCTIONS = {
    (2, 10, 1): mpmath_tukey_lambda_quantile,
    (2, 10, 2): mpmath_normal_quantile,
    (2, 10, 3): mpmath_gumbel_quantile,
    (2, 10, 4): mpmath_logit,
    (2, 10, 5): mpmath_generalized_extreme_value_quantile,
}

# SLOPES_OF_LINEAR_TERM holds the slope of the linear term of each formula that adds one. Where the rest of the formula
# underflows to 0, that term is all that is left.
SLOPES_OF_LINEAR_TERM = {(2, 10, 1): TINY_LINEAR_TERM_SLOPE}


# ==================================================================================================
#  Specs
# ==================================================================================================
def quantile_function_formula_in_mpmath(mpmath_quantile, slope_of_linear_term, x, c, *param_values):
    """Return the quantile at ``x``, minus the mean of the quantiles at both bounds, plus ``c``, and plus a linear term
    with the root 1/2."""
    *shape_params, d1, d2 = param_values
    with mpmath.workdps(50):
        # Here, 1 - d2 is exact, while the upper bound b is its rounded value
        value_at_a, value_at_b, value_at_x = (
            mpmath_quantile(p, *shape_params) for p in (mpmath.mpf(d1), 1 - mpmath.mpf(d2), mpmath.mpf(x))
        )
        linear_term = slope_of_linear_term * (mpmath.mpf(x) - 0.5)
        return value_at_x - (value_at_a + value_at_b) / 2 + c + linear_term


def x_values(problem, _c):
    """Return equally spaced x-values from ``a`` to ``b``."""
    a, b = problem.a, problem.b
    return a, 0.75 * a + 0.25 * b, 0.5 * (a + b), 0.25 * a + 0.75 * b, b


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=functools.partial(
            quantile_function_formula_in_mpmath, mpmath_quantile, SLOPES_OF_LINEAR_TERM.get(formula_number, 0.0)
        ),
        x_values_at_each_c=x_values,
    )
    for formula_number, mpmath_quantile in MPMATH_QUANTILE_FUNCTIONS.items()
)
