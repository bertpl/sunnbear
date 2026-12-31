"""The formulas of the complete elliptic integrals keep their precision next to their root."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

from .mpmath_comparison_specs import (
    complete_integral_of_the_1st_kind_in_mpmath,
    complete_integral_of_the_2nd_kind_in_mpmath,
    complete_integral_of_the_3rd_kind_in_mpmath,
)

_FORMULAS = [
    pytest.param((2, 7, 9, 3), complete_integral_of_the_1st_kind_in_mpmath, id="1st-kind"),
    pytest.param((2, 7, 9, 4), complete_integral_of_the_2nd_kind_in_mpmath, id="2nd-kind"),
    pytest.param((2, 7, 9, 6), complete_integral_of_the_3rd_kind_in_mpmath, id="3rd-kind"),
]
# Each entry is a value of c as a fraction of d, the distance from the root to 1: c is 0, shifts x, or stretches it.
_FRACTIONS_OF_D = [0.0, 0.25, -0.25]


@pytest.mark.parametrize("formula_number, mpmath_function", _FORMULAS)
@pytest.mark.parametrize("fraction_of_d", _FRACTIONS_OF_D)
def test_formula_keeps_full_precision_next_to_its_root(formula_number, mpmath_function, fraction_of_d):
    """The fixed test problems are within 1e-13 of mpmath, relatively, at floats next to their root and at ``1e-9*d``
    right of it.

    Left of ``x = 1/2``, ``1 - x`` is rarely a float, so a formula that rounds it would lose this precision. For a root
    at 0, the floats next to it are subnormal, so the test takes the spacing of the floats at ``d`` there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        params = dict(zip(formula.param_names, candidate.id.param_values, strict=True))
        d = params["d"]
        c = fraction_of_d * d
        root = 1.0 - d + c
        if root == 0.0:
            spacing = math.ulp(d)
        else:
            spacing = math.ulp(root)
        for x in (root - 2.0 * spacing, root - spacing, root + spacing, root + 1e-9 * d):
            expected = float(mpmath_function(x, c, *candidate.id.param_values))
            assert expected != 0.0
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)
