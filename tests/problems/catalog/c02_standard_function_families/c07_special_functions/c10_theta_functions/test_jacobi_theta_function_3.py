"""The formula of the 3rd Jacobi theta function changes its sign next to its roots."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 10, 2)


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
        r = d if d > 0.0 else 0.5 * math.pi + d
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
