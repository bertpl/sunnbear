"""The formula of the 3rd Jacobi theta function agrees with mpmath and changes its sign next to its roots."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.utils.math_functions.special_functions.mpmath_theta_functions import mpmath_jacobi_theta_3_by_gaussian_sum

_FORMULA_NUMBER = (2, 7, 10, 2)


def _first_root(d: float) -> float:
    """Return the location of the first root at ``c = 0`` as the formula defines it."""
    if d > 0.0:
        return d
    else:
        return 0.5 * math.pi + d


def test_formula_agrees_with_mpmath():
    """At each recipe's first, middle and last tuple, the formula is within 1e-12 of mpmath, relatively, at x-values
    from the bounds to ``10^-6`` times the root's distance from the crest and from the lowest point next to it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        q1, n, d, _ = candidate.id.param_values
        r = _first_root(d)
        x_values = [candidate.a, 0.5 * r, r - 1e-6 * r, r + 1e-6 * (0.5 * math.pi - r), 0.5 * (r + 0.5 * math.pi)]
        x_values += [n * math.pi + 0.5 * r, candidate.b]
        for x in x_values:
            with mpmath.workdps(80):
                value_at_r = mpmath_jacobi_theta_3_by_gaussian_sum(mpmath.mpf(r), q1)
                expected = float(mpmath_jacobi_theta_3_by_gaussian_sum(mpmath.mpf(x), q1) - value_at_r)
            assert candidate.xc_fun(x, 0.0) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("c", [0.0, 0.1])
def test_formula_changes_sign_at_its_first_middle_and_last_roots(c):
    """Every candidate changes its sign within 4 floats of its first, middle and last roots, and keeps that sign halfway
    to the nearest crest and halfway to the nearest lowest point.

    Next to a lowest point, ``theta_3`` changes so slowly that subtracting 2 of its float64 values would give 0 on a
    band around the root.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        _, n, d, _ = candidate.id.param_values
        r = _first_root(d)
        # the roots are r, pi - r, pi + r, 2*pi - r, 2*pi + r, ..., n*pi + r, so the middle one lies left of its crest
        # if n is odd
        middle_crest = math.ceil(0.5 * n)
        middle_side = 1.0 - 2.0 * (n % 2.0)
        for i_crest, side in ((0.0, 1.0), (middle_crest, middle_side), (n, 1.0)):
            with mpmath.workdps(40):
                root = i_crest * mpmath.pi + side * mpmath.mpf(r) + mpmath.mpf(c)
                four_ulps = 4.0 * math.ulp(float(root))
                x_values_toward_crest = [float(root - side * distance) for distance in (four_ulps, 0.5 * r)]
                x_values_toward_lowest_point = [
                    float(root + side * distance) for distance in (four_ulps, 0.5 * (0.5 * math.pi - r))
                ]
            for x in x_values_toward_crest:
                assert candidate.xc_fun(x, c) > 0.0, (candidate.id, i_crest, x)
            for x in x_values_toward_lowest_point:
                assert candidate.xc_fun(x, c) < 0.0, (candidate.id, i_crest, x)
