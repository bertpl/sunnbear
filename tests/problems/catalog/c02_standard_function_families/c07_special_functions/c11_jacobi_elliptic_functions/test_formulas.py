"""The formulas of the Jacobi elliptic functions cn and dn agree with mpmath, and change their sign at their roots."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.math_functions import jacobi_quarter_period
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

# m = 1 - m1 needs 211 digits to hold an m1 of 2^-700.
_MPMATH_DIGITS = 260


def _cn_root(param_values: tuple[float, ...], i_root: int) -> mpmath.mpf:
    """Return the root of cn with index ``i_root`` at ``c = 0``: an odd multiple of the quarter period."""
    m1, _, _, _ = param_values
    return (2 * i_root + 1) * _quarter_period(m1)


def _dn_root(param_values: tuple[float, ...], i_root: int) -> mpmath.mpf:
    """Return the root of dn minus its level with index ``i_root`` at ``c = 0``: right or left of a crest."""
    m1, _, d, _ = param_values
    if d > 0.0:
        r = mpmath.mpf(d)
    else:
        r = mpmath.mpf(jacobi_quarter_period(m1) + d)
    if i_root % 2 == 0:
        return i_root * _quarter_period(m1) + r
    else:
        return (i_root + 1) * _quarter_period(m1) - r


def _quarter_period(m1: float) -> mpmath.mpf:
    """Return the quarter period of sn and cn for the parameter ``1 - m1``."""
    return mpmath.pi / (2 * mpmath.agm(1, mpmath.sqrt(m1)))


# Each entry holds the number of a formula, its roots, and the name of its function in mpmath.
_FORMULAS = [
    pytest.param((2, 7, 11, 2), _cn_root, "cn", id="cn"),
    pytest.param((2, 7, 11, 3), _dn_root, "dn", id="dn"),
]


@pytest.mark.parametrize("formula_number, root_function, mpmath_name", _FORMULAS)
def test_formula_agrees_with_mpmath(formula_number, root_function, mpmath_name):
    """At each recipe's first, middle and last tuple, the formula is within 1e-12 of mpmath, relatively, at x-values
    from the bounds to next to the first root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b = candidate.a, candidate.b
        with mpmath.workdps(_MPMATH_DIGITS):
            m = 1 - mpmath.mpf(candidate.id.param_values[0])
            root = root_function(candidate.id.param_values, 0)
            level = mpmath.ellipfun(mpmath_name, root, m=m)
            r = float(root)
            for x in (a, 0.5 * (a + r), r - 1e-6 * (r - a), r + 1e-6 * (r - a), 0.5 * (r + b), b):
                expected = mpmath.ellipfun(mpmath_name, x, m=m) - level
                assert abs(candidate.xc_fun(x, 0.0) - expected) <= 1e-12 * abs(expected), (candidate.id, x)


@pytest.mark.parametrize("formula_number, root_function, mpmath_name", _FORMULAS)
@pytest.mark.parametrize("c", [0.0, 0.1])
def test_formula_changes_sign_at_its_first_middle_and_last_roots(formula_number, root_function, mpmath_name, c):
    """Every candidate changes its sign within 4 ulps of its first 2 roots, its middle root and its last root, and keeps
    the new sign up to halfway to the closest other root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        n = int(candidate.id.param_values[1])
        for i_root in {0, min(1, 2 * n), n, 2 * n}:
            # f is negative right of a root with an even index, and positive right of one with an odd index
            sign_right_of_root = 2.0 * (i_root % 2) - 1.0
            with mpmath.workdps(40):
                previous_root, root, next_root = (
                    root_function(candidate.id.param_values, i) + c for i in (i_root - 1, i_root, i_root + 1)
                )
                distance_to_closest_root = min(root - previous_root, next_root - root)
                for distance in (4.0 * math.ulp(float(root)), 0.5 * distance_to_closest_root):
                    x_left, x_right = float(root - distance), float(root + distance)
                    assert candidate.xc_fun(x_right, c) * sign_right_of_root > 0.0, (candidate.id, i_root, distance)
                    assert candidate.xc_fun(x_left, c) * sign_right_of_root < 0.0, (candidate.id, i_root, distance)
