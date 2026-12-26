"""This package holds the gamma function and related functions, and the Bernoulli numbers in their series.

The functions with the prefix ``dd_`` take a double-double and return one.
"""

from .barnes_g_function import dd_barnes_g_function
from .gamma_and_digamma import (
    approximate_digamma,
    dd_digamma,
    dd_gamma_function,
    dd_log_abs_gamma,
    dd_reciprocal_gamma,
    gamma_function,
    gamma_function_difference,
    reciprocal_gamma_of_sum,
)
from .hadamards_gamma_function import dd_hadamards_gamma_function

__all__ = [
    "approximate_digamma",
    "dd_barnes_g_function",
    "dd_digamma",
    "dd_gamma_function",
    "dd_hadamards_gamma_function",
    "dd_log_abs_gamma",
    "dd_reciprocal_gamma",
    "gamma_function",
    "gamma_function_difference",
    "reciprocal_gamma_of_sum",
]
