"""The formulas of the Airy functions, their derivatives and the Scorer functions change sign on every interval that
their parameter conditions accept, and ``c`` shifts or stretches the curve of the Scorer function Hi.
"""

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.shifted_or_stretched_position import mpmath_position_shifted_or_stretched_about_upper_bound

_AI_NUMBER = (2, 7, 5, 1)
_BI_NUMBER = (2, 7, 5, 2)
_AI_DERIVATIVE_NUMBER = (2, 7, 5, 3)
_BI_DERIVATIVE_NUMBER = (2, 7, 5, 4)
_GI_NUMBER = (2, 7, 5, 5)
_HI_NUMBER = (2, 7, 5, 6)


# ==================================================================================================
#  Agreement with mpmath
# ==================================================================================================
@pytest.mark.parametrize("c", [0.25, -0.25, -100.0])
@pytest.mark.parametrize("param_values", [(-1024.0, -4096.0, 3.0), (-4.0, -16.0, 64.0), (40.0, -8.0, 48.0)])
def test_scorer_hi_stretches_x_about_the_upper_bound_for_a_negative_c(param_values, c):
    """The formula of Hi is ``Hi(u) - Hi(r)``: for ``c >= 0``, ``u`` is ``x - c``, and for ``c < 0``, ``u`` is x
    stretched about ``b``."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_HI_NUMBER).build_candidate(param_values)
    r, a, b = param_values

    # --- act / assert -----------------
    for x in (a, 0.5 * (a + r), r, 0.5 * (r + b), b):
        with mpmath.workdps(50):
            u = mpmath_position_shifted_or_stretched_about_upper_bound(x, c, r, b)
            expected = float(mpmath.scorerhi(u) - mpmath.scorerhi(r))
        assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-11, abs=0.0), x


# ==================================================================================================
#  Parameter conditions
# ==================================================================================================
@pytest.mark.parametrize(
    "formula_number, r_or_d_values",
    [
        pytest.param(_AI_NUMBER, (0.0, 2.0**-20, 0.5, 3.0, 64.0), id="ai"),
        pytest.param(_BI_NUMBER, (0.0, 2.0**-20, 0.5, 3.0, 63.0), id="bi"),
        pytest.param(_AI_DERIVATIVE_NUMBER, (0.0, 2.0**-20, 0.5, 3.0, 64.0), id="ai_derivative"),
        pytest.param(_BI_DERIVATIVE_NUMBER, (0.0, 2.0**-20, 0.5, 3.0, 63.0), id="bi_derivative"),
        pytest.param(_GI_NUMBER, (0.0, 2.0**-20, 0.5, 3.0, 2.0**20), id="gi"),
    ],
)
def test_param_conditions_give_opposite_signs_at_both_bounds(formula_number, r_or_d_values):
    """On a grid of parameter values, the parameter conditions accept only tuples whose formula has opposite signs at
    both bounds at ``c = 0``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    grid = [
        (n, r_or_d, b)
        for n in (0.0, 1.0, 2.0, 3.0, 4.0, 1024.0, 1025.0, 2.0**31 - 1.0, 2.0**31)
        for r_or_d in r_or_d_values
        for b in (0.25, 1.0, 10.0, 64.0, 2.0**40)
    ]

    # --- act --------------------------
    accepted_on_grid = [t for t in grid if formula.check_param_tuple_validity(*t)]

    # --- assert -----------------------
    assert 0 < len(accepted_on_grid) < len(grid)
    for param_values in accepted_on_grid:
        a, b = formula.interval_bounds(*param_values)
        f = formula.bind_xc_fun(param_values)
        assert f(a, 0.0) * f(b, 0.0) < 0.0, param_values
