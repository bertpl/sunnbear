"""The formulas of the Airy functions (2.12.8) agree with mpmath, keep their precision next to their root, and evaluate
no x left of the range in which the Airy functions are computed."""

import mpmath
import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation.check2_c_range_calibration import (
    calibrate_c_range,
)
from sunnbear._core.problems.catalog.c02_standard_function_families.c12_special_functions.c08_airy_functions import (
    airy_function_zeros,
)
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.math_functions import LOWEST_AIRY_X

# Each entry holds the number of a formula ``F(x - c) - F(r)``, its table of zeros, and ``F`` as computed with mpmath.
_FORMULAS = [
    pytest.param((2, 12, 8, 1), airy_function_zeros.AIRY_AI_ZEROS, mpmath.airyai, id="ai"),
    pytest.param((2, 12, 8, 2), airy_function_zeros.AIRY_BI_ZEROS, mpmath.airybi, id="bi"),
]
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize(
    "zeros, mpmath_zero",
    [
        pytest.param(airy_function_zeros.AIRY_AI_ZEROS, mpmath.airyaizero, id="ai"),
        pytest.param(airy_function_zeros.AIRY_BI_ZEROS, mpmath.airybizero, id="bi"),
    ],
)
def test_tables_hold_the_zeros_of_mpmath(zeros, mpmath_zero):
    """Each table holds the float64 values of mpmath's first zeros, counted from the right."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = [float(mpmath_zero(m)) for m in range(1, len(zeros) + 1)]

    # --- assert -----------------------
    assert list(zeros) == expected


@pytest.mark.parametrize("formula_number, zeros, mpmath_function", _FORMULAS)
@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_next_to_its_root(formula_number, zeros, mpmath_function, c):
    """At ``2^-44`` of the interval's width on each side of its root, every candidate is nonzero, with the same sign as
    at the bound on that side.

    Next to a level crossing, the 2 values of ``F`` differ by about ``F'(r)*u``, with ``u`` the offset from the root, so
    a plain difference of the 2 float64 values would be rounding noise on a band around the root.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        m, d, _, _ = candidate.id.param_values
        root = zeros[int(m) - 1] + d + c
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        is_positive_at_a = candidate.xc_fun(candidate.a, 0.0) > 0.0
        assert (candidate.xc_fun(root - distance, c) > 0.0) == is_positive_at_a, candidate.id
        assert (candidate.xc_fun(root + distance, c) > 0.0) != is_positive_at_a, candidate.id
        assert candidate.xc_fun(root - distance, c) != 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) != 0.0, candidate.id


@pytest.mark.parametrize("formula_number, zeros, mpmath_function", _FORMULAS)
def test_formula_agrees_with_mpmath(formula_number, zeros, mpmath_function):
    """At each recipe's first, middle and last tuple, the formula is within 1e-13 of mpmath, relatively, at x-values
    from the bounds to ``10^-6`` of the interval's width from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.is_param_tuple_valid(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            m, d, _, _ = param_values
            candidate = formula.build_candidate(param_values)
            a, b, r = candidate.a, candidate.b, zeros[int(m) - 1] + d
            for x in (a, 0.5 * (a + r), r - 1e-6 * (b - a), r + 1e-6 * (b - a), 0.5 * (r + b), b):
                with mpmath.workdps(60):
                    expected = mpmath_function(mpmath.mpf(x))
                    if d != 0.0:
                        expected -= mpmath_function(mpmath.mpf(r))
                assert candidate.xc_fun(x, 0.0) == pytest.approx(float(expected), rel=1e-13, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("formula_number, zeros, mpmath_function", _FORMULAS)
def test_param_conditions_leave_1_root_in_the_interval(formula_number, zeros, mpmath_function):
    """On a grid of parameter values, the parameter conditions accept only tuples whose formula keeps 1 sign on each
    side of the root at ``c = 0``, and accept every tuple of the formula's recipes."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    grid = [
        (m, d, d1, d2)
        for m in (1.0, 2.0, 6.0)
        for d in (0.0, 0.4, 0.9, 1.5, 3.0, 8.0)
        for d1 in (0.1, 0.6, 1.8, 4.0, 9.0)
        for d2 in (0.1, 0.6, 1.8, 9.0)
    ]
    recipe_tuples = [t for recipe in formula.recipes() for t in recipe.tuples()]

    # --- act --------------------------
    accepted_on_grid = [t for t in grid if formula.is_param_tuple_valid(*t)]

    # --- assert -----------------------
    assert 0 < len(accepted_on_grid) < len(grid)
    assert all(formula.is_param_tuple_valid(*t) for t in recipe_tuples)
    for m, d, d1, d2 in accepted_on_grid:
        f = formula.bind_xc_fun((m, d, d1, d2))
        r = zeros[int(m) - 1] + d
        n = 40
        signs_left = {f(r - d1 * i / n, 0.0) > 0.0 for i in range(1, n + 1)}
        signs_right = {f(r + d2 * i / n, 0.0) > 0.0 for i in range(1, n + 1)}
        assert len(signs_left) == len(signs_right) == 1, (m, d, d1, d2)
        assert signs_left != signs_right, (m, d, d1, d2)


# The calibration of the c-ranges takes over 10 minutes without JIT.
@pytest.mark.only_with_numba_jit
@pytest.mark.parametrize("formula_number, zeros, mpmath_function", _FORMULAS)
def test_c_ranges_stay_right_of_the_lowest_airy_x(formula_number, zeros, mpmath_function):
    """No c-range that candidate validation accepts takes ``x - c`` below `LOWEST_AIRY_X`, where the Airy functions are
    NaN; a change to a recipe that crosses this limit fails here."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    mc_tuples = load_mc_tuples(max(MCTuplesSize))

    # --- act --------------------------
    lowest_xs = {}
    for candidate in formula.build_all_candidates():
        c_range = calibrate_c_range(candidate.xc_fun, candidate.a, candidate.b, mc_tuples=mc_tuples)
        assert not isinstance(c_range, str), (candidate.id, c_range)
        lowest_xs[candidate.id] = candidate.a - c_range.c_max

    # --- assert -----------------------
    assert min(lowest_xs.values()) > LOWEST_AIRY_X + 1.0
