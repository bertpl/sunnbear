"""This module holds the data for checking that the cumulative distributions with bounded support are finite around
their interval."""

from tests.problems.catalog.c02_standard_function_families.distribution_formula_helpers.finite_values import (
    finite_values_specs_with_bounded_support,
)

from .mpmath_comparison_specs import DISTRIBUTIONS

FINITE_VALUES_SPECS = finite_values_specs_with_bounded_support(DISTRIBUTIONS)
