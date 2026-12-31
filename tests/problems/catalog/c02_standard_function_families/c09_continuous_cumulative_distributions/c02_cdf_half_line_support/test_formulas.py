"""Every CDF formula with half-line support keeps full precision next to its root, and takes the
limits of the CDF at the support's end and at infinity."""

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
@pytest.mark.parametrize("c", [0.05, -0.07])
def test_formula_changes_sign_beside_its_root(formula_number, c):
    """Every candidate's function is nonzero 2 floats below and 2 floats above the float nearest its root ``r + c``,
    with opposite signs.

    Computing ``f`` as the plain float difference of the 2 CDF values would make it exactly 0 on an interval of x around
    the root, about as wide as the spacing of the floats near the CDF's value at the root divided by the density there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r = candidate.id.param_values[-3]
        x_root = r + c
        below = candidate.xc_fun(math.nextafter(math.nextafter(x_root, -math.inf), -math.inf), c)
        above = candidate.xc_fun(math.nextafter(math.nextafter(x_root, math.inf), math.inf), c)
        assert below < 0.0 < above, candidate.id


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
