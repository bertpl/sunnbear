"""This module holds the data for checking that the cumulative distributions with bounded support are finite around
their interval."""

from tests.problems.catalog.c02_standard_function_families.distribution_formula_helpers.finite_values import (
    x_and_c_values_around_interval,
)
from tests.problems.helpers.finite_values import FiniteValuesSpec

from .mpmath_comparison_specs import DISTRIBUTIONS

FINITE_VALUES_SPECS = tuple(
    FiniteValuesSpec(formula_number=formula_number, x_and_c_values=x_and_c_values_around_interval)
    for formula_number in DISTRIBUTIONS
)
