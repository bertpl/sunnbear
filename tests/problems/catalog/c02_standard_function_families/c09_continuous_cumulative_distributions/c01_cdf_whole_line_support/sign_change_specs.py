"""This module holds the data for checking the sign of the cumulative distributions with whole-line support next to
their root.

Computing ``f`` as the plain float difference of the CDF at x and at the root would make it exactly 0 on an interval of
x around the root, about as wide as the spacing of the floats near the CDF's value at the root divided by the density
there.
"""

from tests.problems.catalog.c02_standard_function_families.distribution_formula_helpers.sign_change import (
    sign_change_specs_of_distributions,
)

from .mpmath_comparison_specs import DISTRIBUTIONS

SIGN_CHANGE_SPECS = sign_change_specs_of_distributions(DISTRIBUTIONS, sign_right_of_root=1.0)
