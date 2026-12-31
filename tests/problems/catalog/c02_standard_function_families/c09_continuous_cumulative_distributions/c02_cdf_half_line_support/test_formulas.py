"""Every CDF formula with half-line support takes the limits of the CDF at the support's end and at infinity."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.utils.math_functions.distributions.mpmath_cdf_differences import (
    MPMATH_CDFS_AND_COMPLEMENTS,
)

from .mpmath_comparison_specs import DISTRIBUTIONS


def test_the_distributions_name_every_formula_with_half_line_support():
    """`DISTRIBUTIONS` names exactly the formulas of the category "CDF - half-line support"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 9, 2)
    }

    # --- assert -----------------------
    assert set(DISTRIBUTIONS) == formula_numbers_in_category


@pytest.mark.parametrize("formula_number", DISTRIBUTIONS)
def test_formula_takes_the_cdf_limits_at_the_support_end_and_at_infinity(formula_number):
    """At the support's end, ``f`` is ``-F(r)``, and where ``y`` is infinite, ``1 - F(r)``, as mpmath gives them."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    cdf, cdf_complement = MPMATH_CDFS_AND_COMPLEMENTS[DISTRIBUTIONS[formula_number]]
    param_values = next(t for t in formula.recipes()[0].tuples() if formula.check_param_tuple_validity(*t))
    candidate = formula.build_candidate(param_values)
    *shape_values, r, _, _ = param_values
    with mpmath.workdps(60):
        expected_at_end = -float(cdf(mpmath.mpf(r), *shape_values))
        expected_at_infinity = float(cdf_complement(mpmath.mpf(r), *shape_values))

    # --- act / assert -----------------
    assert candidate.xc_fun(0.0, 0.0) == pytest.approx(expected_at_end, rel=1e-12)
    assert candidate.xc_fun(math.inf, 0.0) == pytest.approx(expected_at_infinity, rel=1e-12)
