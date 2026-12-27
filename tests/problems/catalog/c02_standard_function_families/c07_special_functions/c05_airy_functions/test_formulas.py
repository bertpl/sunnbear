"""The formulas of the Airy functions, their derivatives and the Scorer functions agree with mpmath, keep their
precision next to a root, and change sign on every interval that their parameter conditions accept.
"""

import functools
import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

_AI_NUMBER = (2, 7, 5, 1)
_BI_NUMBER = (2, 7, 5, 2)
_AI_DERIVATIVE_NUMBER = (2, 7, 5, 3)
_BI_DERIVATIVE_NUMBER = (2, 7, 5, 4)
_GI_NUMBER = (2, 7, 5, 5)
_HI_NUMBER = (2, 7, 5, 6)
_X_OF_LAST_CREST_OF_AI = -1.018792971647471
_X_OF_MAXIMUM_OF_GI = 0.609075417073051
# Bisection narrows the interval to 2^-40 of its width in 40 evaluations. The test next to a root evaluates the formula
# closer to the root than that, at 2^-44 of the interval's width.
_LOG2_DISTANCE_FROM_ROOT = -44


# ==================================================================================================
#  Agreement with mpmath
# ==================================================================================================
def _reference_value(mpmath_function, level_setting_root_of, x, *param_values):
    """Return ``F(x)``, minus ``F(r)`` if `level_setting_root_of` gives a root ``r`` that sets a level."""
    r = level_setting_root_of(*param_values)
    if r is None:
        return mpmath_function(mpmath.mpf(x))
    else:
        return mpmath_function(mpmath.mpf(x)) - mpmath_function(mpmath.mpf(r))


def _level_setting_root_or_none(reference_point, _n, distance_or_r, _b):
    """Return the root that sets the level of a formula with the parameters ``n``, ``d`` or ``r``, and ``b``, or None
    without a level.

    `reference_point` is the x from which ``d`` is measured, or 0 for a formula with the parameter ``r``.
    """
    if distance_or_r == 0.0:
        return None
    else:
        return reference_point + distance_or_r


_LEVEL_SETTING_ROOT_OF_AI = functools.partial(_level_setting_root_or_none, _X_OF_LAST_CREST_OF_AI)
_LEVEL_SETTING_ROOT_OF_GI = functools.partial(_level_setting_root_or_none, _X_OF_MAXIMUM_OF_GI)
# Bi, Ai' and Bi' have the root ``r`` itself as a parameter
_LEVEL_SETTING_ROOT_OF_BI_AND_DERIVATIVES = functools.partial(_level_setting_root_or_none, 0.0)


@pytest.mark.parametrize(
    "formula_number, reference",
    [
        pytest.param(
            _AI_NUMBER,
            functools.partial(_reference_value, mpmath.airyai, _LEVEL_SETTING_ROOT_OF_AI),
            id="ai",
        ),
        pytest.param(
            _BI_NUMBER,
            functools.partial(_reference_value, mpmath.airybi, _LEVEL_SETTING_ROOT_OF_BI_AND_DERIVATIVES),
            id="bi",
        ),
        pytest.param(
            _AI_DERIVATIVE_NUMBER,
            functools.partial(
                _reference_value,
                functools.partial(mpmath.airyai, derivative=1),
                _LEVEL_SETTING_ROOT_OF_BI_AND_DERIVATIVES,
            ),
            id="ai_derivative",
        ),
        pytest.param(
            _BI_DERIVATIVE_NUMBER,
            functools.partial(
                _reference_value,
                functools.partial(mpmath.airybi, derivative=1),
                _LEVEL_SETTING_ROOT_OF_BI_AND_DERIVATIVES,
            ),
            id="bi_derivative",
        ),
        pytest.param(
            _GI_NUMBER,
            functools.partial(_reference_value, mpmath.scorergi, _LEVEL_SETTING_ROOT_OF_GI),
            id="gi",
        ),
        pytest.param(_HI_NUMBER, functools.partial(_reference_value, mpmath.scorerhi, lambda r, _a, _b: r), id="hi"),
    ],
)
def test_formula_agrees_with_mpmath(formula_number, reference):
    """At each recipe's first, middle and last tuple, the formula at ``c = 0`` is within 1e-11 of mpmath, relatively,
    across the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b = candidate.a, candidate.b
        for share in (0.0, 1e-9, 0.003, 0.21, 0.5, 0.77, 0.999, 1.0):
            x = a + share * (b - a)
            with mpmath.workdps(50):
                expected = float(reference(x, *candidate.id.param_values))
            assert candidate.xc_fun(x, 0.0) == pytest.approx(expected, rel=1e-11, abs=0.0), (candidate.id, x)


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
            if c >= 0.0:
                u = mpmath.mpf(x) - c
            else:
                u = b - (b - mpmath.mpf(x)) * (b - r) / (b - r - c)
            expected = float(mpmath.scorerhi(u) - mpmath.scorerhi(r))
        assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-11, abs=0.0), x


# ==================================================================================================
#  Next to a root
# ==================================================================================================
def _rightmost_root(level_setting_root_of, root_without_level, *param_values):
    """Return the root that sets the level, or `root_without_level` if `level_setting_root_of` gives None."""
    root = level_setting_root_of(*param_values)
    if root is None:
        return root_without_level
    else:
        return root


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
@pytest.mark.parametrize(
    "formula_number, rightmost_root_of",
    [
        # without a level, the rightmost root is that of the function, which mpmath computed
        pytest.param(
            _AI_NUMBER,
            functools.partial(_rightmost_root, _LEVEL_SETTING_ROOT_OF_AI, -2.338107410459767),
            id="ai",
        ),
        pytest.param(
            _BI_NUMBER,
            functools.partial(_rightmost_root, _LEVEL_SETTING_ROOT_OF_BI_AND_DERIVATIVES, -1.173713222709128),
            id="bi",
        ),
        pytest.param(
            _AI_DERIVATIVE_NUMBER,
            functools.partial(_rightmost_root, _LEVEL_SETTING_ROOT_OF_BI_AND_DERIVATIVES, -1.018792971647471),
            id="ai_derivative",
        ),
        pytest.param(
            _BI_DERIVATIVE_NUMBER,
            functools.partial(_rightmost_root, _LEVEL_SETTING_ROOT_OF_BI_AND_DERIVATIVES, -2.294439682614123),
            id="bi_derivative",
        ),
        pytest.param(
            _GI_NUMBER,
            functools.partial(_rightmost_root, _LEVEL_SETTING_ROOT_OF_GI, -0.7376403323201061),
            id="gi",
        ),
        pytest.param(_HI_NUMBER, lambda r, _a, _b: r, id="hi"),
    ],
)
def test_formula_changes_sign_next_to_its_rightmost_root(formula_number, rightmost_root_of, c):
    """At `_LOG2_DISTANCE_FROM_ROOT`'s share of the interval's width on both sides of its rightmost root, or at 4 ulps
    if that is more, every candidate is nonzero, with opposite signs.

    Next to a root close to an extremum, or on a flat tail, a plain difference of 2 float64 values would be rounding
    noise there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = rightmost_root_of(*candidate.id.param_values) + c
        distance = max((candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT, 4.0 * math.ulp(root))
        value_left, value_right = candidate.xc_fun(root - distance, c), candidate.xc_fun(root + distance, c)
        assert min(value_left, value_right) < 0.0 < max(value_left, value_right), candidate.id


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
    accepted_on_grid = [t for t in grid if formula.is_param_tuple_valid(*t)]

    # --- assert -----------------------
    assert 0 < len(accepted_on_grid) < len(grid)
    for param_values in accepted_on_grid:
        a, b = formula.interval_bounds(*param_values)
        f = formula.bind_xc_fun(param_values)
        assert f(a, 0.0) * f(b, 0.0) < 0.0, param_values
