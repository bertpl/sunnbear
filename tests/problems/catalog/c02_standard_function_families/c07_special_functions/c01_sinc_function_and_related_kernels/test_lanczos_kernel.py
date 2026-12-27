"""The Lanczos kernel's formula agrees with mpmath, and keeps its precision next to its root."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

_FORMULA_NUMBER = (2, 7, 1, 4)


def _mpmath_lanczos_kernel(x: mpmath.mpf, n: float) -> mpmath.mpf:
    """Return ``sinc(x)*sinc(x/n)`` in mpmath, and 0 from ``|x| = n`` on."""
    if abs(x) < n:
        return mpmath.sincpi(x) * mpmath.sincpi(x / n)
    else:
        return mpmath.mpf(0)


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -0.1])
def test_formula_agrees_with_mpmath(c):
    """The formula agrees with mpmath from the bounds of the interval to close to the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b = candidate.a, candidate.b
        n, r, _ = candidate.id.param_values
        if r > 0.0:
            r0 = r
        else:
            r0 = n + r
        root = r0 + c
        for x in (a, 0.5 * r0 + c, root - 1e-9 * r0, root + 1e-9 * r0, 0.5 * (r0 + n) + c, n + c, b):
            with mpmath.workdps(60):
                expected = float(
                    _mpmath_lanczos_kernel(mpmath.mpf(x) - mpmath.mpf(c), n) - _mpmath_lanczos_kernel(mpmath.mpf(r0), n)
                )
            # the error of the double-doubles is 1e-30
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=1e-30), (candidate.id, x)


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
def test_formula_changes_sign_next_to_its_root(c):
    """Every candidate has opposite signs 2 ulps below and 2 ulps above its root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        n, r, _ = candidate.id.param_values
        if r > 0.0:
            root = r + c
        else:
            root = n + r + c
        distance = 2.0 * math.ulp(root)
        value_left, value_right = candidate.xc_fun(root - distance, c), candidate.xc_fun(root + distance, c)
        assert min(value_left, value_right) < 0.0 < max(value_left, value_right), candidate.id
