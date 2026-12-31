"""The exponential integral Ei's formula keeps its precision next to its root."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

from .mpmath_comparison_specs import root_of_exponential_integral_ei_at_c_0

_FORMULA_NUMBER = (2, 7, 3, 1)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root, or 2 floats from the root if that is further.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_next_to_its_root(c):
    """Every candidate is nonzero on each side of its root, with the same sign as at the bound on that side.

    Toward minus infinity, where ``Ei`` approaches 0, the 2 values of ``Ei`` differ by about ``Ei(r)*offset``, with
    ``offset`` the offset from the root, and next to the singularity by about ``offset/r``, so a plain difference of the
    2 float64 values would be rounding noise on a band around the root.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        w, r, _, _ = candidate.id.param_values
        root = root_of_exponential_integral_ei_at_c_0(w, r) * math.exp(c)
        # far from 0, 2^-44 of a narrow interval's width can be less than the spacing of the floats at the root
        distance = max((candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT, 2.0 * math.ulp(root))
        is_positive_at_a = candidate.xc_fun(candidate.a, 0.0) > 0.0
        assert (candidate.xc_fun(root - distance, c) > 0.0) == is_positive_at_a, candidate.id
        assert (candidate.xc_fun(root + distance, c) > 0.0) != is_positive_at_a, candidate.id
        assert candidate.xc_fun(root - distance, c) != 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) != 0.0, candidate.id
