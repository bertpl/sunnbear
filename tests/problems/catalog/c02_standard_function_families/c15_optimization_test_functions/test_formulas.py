"""The formulas of the optimization test functions agree with the functions as usually written, computed by mpmath, and
keep their precision next to a root at a very low level."""

import itertools
import math
from functools import partial

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

# mpmath computes the reference values with this many decimal digits.
_MPMATH_DIGITS = 50


# ==================================================================================================
#  The functions as usually written
# ==================================================================================================
def _mpmath_ackley_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Ackley function in 1 dimension, as usually written."""
    trend_part = -20 * mpmath.exp(-mpmath.mpf(1) / 5 * abs(x))
    return trend_part - mpmath.exp(mpmath.cos(2 * mpmath.pi * x)) + 20 + mpmath.e


def _mpmath_griewank_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Griewank function in 1 dimension, as usually written."""
    return x**2 / 4000 - mpmath.cos(x) + 1


def _mpmath_gramacy_lee_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Gramacy-Lee function, as usually written."""
    return mpmath.sin(10 * mpmath.pi * x) / (2 * x) + (x - 1) ** 4


def _mpmath_rastrigin_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Rastrigin function in 1 dimension, as usually written."""
    return x**2 - 10 * mpmath.cos(2 * mpmath.pi * x) + 10


def _mpmath_forrester_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Forrester function, as usually written."""
    return (6 * x - 2) ** 2 * mpmath.sin(12 * x - 4)


def _mpmath_levy_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Levy function in 1 dimension, as usually written."""
    w = 1 + (x - 1) / 4
    return mpmath.sin(mpmath.pi * w) ** 2 + (w - 1) ** 2 * (1 + mpmath.sin(2 * mpmath.pi * w) ** 2)


def _mpmath_shubert_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Shubert function in 1 dimension, as usually written."""
    return mpmath.fsum(i * mpmath.cos((i + 1) * x + i) for i in range(1, 6))


def _mpmath_shubert_height(x: mpmath.mpf) -> mpmath.mpf:
    """Return the height of the Shubert function above its lowest value."""
    return _mpmath_shubert_function(x) - _mpmath_shubert_function(_mpmath_shubert_x_of_lowest_minimum())


def _mpmath_shubert_x_of_lowest_minimum() -> mpmath.mpf:
    """Return the x-value of the Shubert function's lowest minimum that is closest to 0."""
    return mpmath.findroot(
        lambda x: mpmath.fsum(i * (i + 1) * mpmath.sin((i + 1) * x + i) for i in range(1, 6)), -1.4251
    )


def _mpmath_styblinski_tang_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Styblinski-Tang function in 1 dimension, as usually written."""
    return (x**4 - 16 * x**2 + 5 * x) / 2


def _mpmath_styblinski_tang_height(x: mpmath.mpf, stationary_x_estimate: float) -> mpmath.mpf:
    """Return the height of the Styblinski-Tang function above its value at its stationary point next to
    `stationary_x_estimate`."""
    stationary_x = _mpmath_styblinski_tang_stationary_x(stationary_x_estimate)
    return _mpmath_styblinski_tang_function(x) - _mpmath_styblinski_tang_function(stationary_x)


def _mpmath_styblinski_tang_stationary_x(stationary_x_estimate: float) -> mpmath.mpf:
    """Return the x-value next to `stationary_x_estimate` where the slope of the Styblinski-Tang function is 0."""
    return mpmath.findroot(lambda x: 4 * x**3 - 32 * x + 5, stationary_x_estimate)


# Each entry holds a formula's number, its function as usually written, a parameter tuple, and x-values at
# ``c = 0``, to which the test adds c. The level 2^-60 is so low that f is close to the function itself, so the relative
# tolerance checks the function's own precision next to its minimum.
#
# The Shubert and Styblinski-Tang formulas measure their level from a minimum or a maximum, so their entries hold the
# function's height above that point. Their x-values stay at least 1e-3 away from that point, because the float of its
# location is only accurate to about 1e-16.
_MPMATH_COMPARISON_CASES = [
    pytest.param(
        (2, 15, 1), _mpmath_ackley_function, (2.0**-60, 64.0), (1e-9, 1e-3, 0.3, 0.5, 7.7, 63.9), id="ackley_low_level"
    ),
    pytest.param((2, 15, 1), _mpmath_ackley_function, (21.0, 32.5), (0.1, 2.0, 12.3, 32.5), id="ackley_high_level"),
    pytest.param((2, 15, 3), _mpmath_griewank_function, (2.0**-60, 64.0), (1e-9, 1e-3, 3.0, 25.0, 64.0), id="griewank"),
    pytest.param((2, 15, 4), _mpmath_gramacy_lee_function, (0.5, 0.5, 8.0), (0.55, 0.77, 1.05, 8.0), id="gramacy_lee"),
    pytest.param(
        (2, 15, 5), _mpmath_rastrigin_function, (2.0**-60, 64.0), (1e-9, 1e-3, 0.4, 7.7, 64.0), id="rastrigin"
    ),
    pytest.param(
        (2, 15, 6), _mpmath_forrester_function, (0.0, 0.1, 0.5), (0.1, 0.25, 0.333, 0.334, 0.5), id="forrester"
    ),
    pytest.param((2, 15, 7), _mpmath_levy_function, (2.0**-60, 64.0), (1.0 + 2.0**-20, 1.4, 7.7, 64.0), id="levy"),
    pytest.param(
        (2, 15, 8), _mpmath_shubert_height, (0.0, 2.0**-60, 0.5), (-1.424, -1.3, 0.3, 4.0), id="shubert_low_level"
    ),
    pytest.param(
        (2, 15, 8), _mpmath_shubert_height, (6.0, 13.0, 0.5), (0.0, 10.0, 17.0, 36.75), id="shubert_several_periods"
    ),
    pytest.param(
        (2, 15, 10),
        partial(_mpmath_styblinski_tang_height, stationary_x_estimate=-2.9),
        (1.0, 2.0**-60, 64.0),
        (-2.902, -1.0, 2.0, 64.0),
        id="styblinski_tang_above_the_lowest_minimum",
    ),
    pytest.param(
        (2, 15, 10),
        partial(_mpmath_styblinski_tang_height, stationary_x_estimate=0.16),
        (2.0, 2.0**-60, 64.0),
        (-2.9, 0.155, 0.158, 64.0),
        id="styblinski_tang_above_the_local_maximum",
    ),
]


@pytest.mark.parametrize("formula_number, mpmath_function, param_values, x_values_at_c_0", _MPMATH_COMPARISON_CASES)
@pytest.mark.parametrize("c", [0.0, 0.125])
def test_formula_agrees_with_the_function_as_usually_written(
    formula_number, mpmath_function, param_values, x_values_at_c_0, c
):
    """The formula is within a relative 1e-12 of ``F(x - c) - d``, with ``F`` computed by mpmath."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidate = formula.build_candidate(param_values)
    d = param_values[formula.param_names.index("d")]

    # --- act / assert -----------------
    for x in (x_at_c_0 + c for x_at_c_0 in x_values_at_c_0):
        with mpmath.workdps(_MPMATH_DIGITS):
            expected = float(mpmath_function(mpmath.mpf(x) - mpmath.mpf(c)) - mpmath.mpf(d))
        assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), x


@pytest.mark.parametrize("c", [0.0, 0.125])
def test_schwefel_formula_agrees_with_the_function_of_a_scaled_x(c):
    """The Schwefel formula is within a relative 1e-12 of ``F(x*exp(-c/n)) - d``, with ``F`` computed by mpmath."""
    # --- arrange ----------------------
    n, d = 8.0, 64.0
    candidate = FormulaRegistry.formula_from_number((2, 15, 2)).build_candidate((n, d))

    # --- act / assert -----------------
    for x in (1e-3, 10.0, 25.0, 400.0, 2000.0, candidate.b):
        with mpmath.workdps(_MPMATH_DIGITS):
            u = mpmath.mpf(x) * mpmath.exp(-mpmath.mpf(c) / mpmath.mpf(n))
            # this is F as usually written, without its constant
            expected = float(-u * mpmath.sin(mpmath.sqrt(abs(u))) - mpmath.mpf(d))
        assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), x


@pytest.mark.parametrize("m", [1, 10, 128])
@pytest.mark.parametrize("c", [0.0, 0.125])
def test_michalewicz_formula_agrees_with_the_function_minus_a_level_below_0(m, c):
    """The Michalewicz formula is within a relative 1e-12 of ``F(x - c) + d``, with ``F`` computed by mpmath."""
    # --- arrange ----------------------
    d = 2.0**-20
    candidate = FormulaRegistry.formula_from_number((2, 15, 9)).build_candidate((float(m), d, 2.2, 0.0))

    # --- act / assert -----------------
    # These are the x-values at c = 0:
    # - the start of the interval;
    # - 1.5 and 1.6, on both sides of pi/2, where the formula switches to another computation of the power;
    # - 2.0, 2.2 and 2.3, in the 1st valley;
    # - 3.8, on the hill at 3.85;
    # - 6.6, in the valley at 6.66.
    for x in (x_at_c_0 + c for x_at_c_0 in (candidate.a, 1.5, 1.6, 2.0, 2.2, 2.3, 3.8, 6.6)):
        with mpmath.workdps(_MPMATH_DIGITS):
            u = mpmath.mpf(x) - mpmath.mpf(c)
            # this is F as usually written, plus d
            expected = float(-mpmath.sin(u) * mpmath.sin(u**2 / mpmath.pi) ** (2 * m) + mpmath.mpf(d))
        assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), x


@pytest.mark.parametrize("m", [2.0**30, 2.0**40])
def test_michalewicz_formula_agrees_with_the_function_in_an_extremely_narrow_valley(m):
    """Inside the 1st valley, the Michalewicz formula is within a relative 1e-8 of ``F(x) + d``, computed by mpmath.

    The tolerance is wider than in the other tests, because the rounding error of the valley's center, up to half the
    spacing of the floats there, is no longer negligible beside the width of so narrow a valley.
    """
    # --- arrange ----------------------
    d = 2.0**-20
    candidate = FormulaRegistry.formula_from_number((2, 15, 9)).build_candidate((m, d, 2.2, 0.0))
    # at this distance from the center, the power has fallen to about 1/e
    half_width = math.pi / (2.0 * candidate.b * math.sqrt(m))

    # --- act / assert -----------------
    for x in (candidate.b + share * half_width for share in (-3.0, -1.0, -0.5, 0.5, 1.0, 3.0)):
        with mpmath.workdps(_MPMATH_DIGITS):
            u = mpmath.mpf(x)
            expected = float(-mpmath.sin(u) * mpmath.sin(u**2 / mpmath.pi) ** (2 * int(m)) + mpmath.mpf(d))
        assert candidate.xc_fun(x, 0.0) == pytest.approx(expected, rel=1e-8, abs=0.0), x


# ==================================================================================================
#  Next to a root
# ==================================================================================================
# Each entry holds:
#
# - a formula's number;
# - the height of its function above the function's lowest value. For most of the functions, the lowest value is 0, so
#   this height is the function as usually written;
# - the formula's parameters for a low level ``d``;
# - an estimate of the formula's lowest root on the interval, as a function of ``d``, which follows from the function's
#   slope or curvature at its minimum.
_FUNCTIONS_AT_A_LOW_LEVEL = [
    pytest.param((2, 15, 1), _mpmath_ackley_function, lambda d: (d, 64.0), lambda d: d / 4, id="ackley"),
    pytest.param(
        (2, 15, 3), _mpmath_griewank_function, lambda d: (d, 64.0), lambda d: mpmath.sqrt(2 * d), id="griewank"
    ),
    pytest.param(
        (2, 15, 5),
        _mpmath_rastrigin_function,
        lambda d: (d, 64.0),
        lambda d: mpmath.sqrt(d / (1 + 20 * mpmath.pi**2)),
        id="rastrigin",
    ),
    pytest.param(
        (2, 15, 7),
        _mpmath_levy_function,
        lambda d: (d, 64.0),
        lambda d: 1 + 4 * mpmath.sqrt(d / (1 + mpmath.pi**2)),
        id="levy",
    ),
    pytest.param(
        (2, 15, 8),
        _mpmath_shubert_height,
        lambda d: (0.0, d, 0.5),
        lambda d: _mpmath_shubert_x_of_lowest_minimum() + mpmath.sqrt(d / 160),
        id="shubert",
    ),
    pytest.param(
        (2, 15, 10),
        partial(_mpmath_styblinski_tang_height, stationary_x_estimate=-2.9),
        lambda d: (1.0, d, 64.0),
        lambda d: _mpmath_styblinski_tang_stationary_x(-2.9) + mpmath.sqrt(d / 17),
        id="styblinski_tang",
    ),
]


@pytest.mark.parametrize(
    "formula_number, mpmath_height_fun, param_values_fun, root_estimate_fun", _FUNCTIONS_AT_A_LOW_LEVEL
)
@pytest.mark.parametrize("d", [2.0**-40, 2.0**-20, 2.0**-10])
def test_formula_changes_sign_next_to_its_root_at_a_low_level(
    formula_number, mpmath_height_fun, param_values_fun, root_estimate_fun, d
):
    """The formula is negative at a relative distance of 1e-14 below its lowest root, and positive at the same distance
    above it.

    As usually written, most of these functions subtract values far larger than such a level, or need their lowest value
    subtracted, so in float64 their sign would be rounding noise there. The Levy function as usually written rounds
    ``1 + (x - 1)/4``, which loses digits of the distance from its minimum.
    """
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate(param_values_fun(d))
    with mpmath.workdps(_MPMATH_DIGITS):
        root = float(mpmath.findroot(lambda x: mpmath_height_fun(x) - d, root_estimate_fun(mpmath.mpf(d))))
    distance = 1e-14 * abs(root)

    # --- act / assert -----------------
    assert candidate.xc_fun(root - distance, 0.0) < 0.0
    assert candidate.xc_fun(root + distance, 0.0) > 0.0


@pytest.mark.parametrize("c", [0.0, 2.0**-30, 0.01, -0.01])
def test_forrester_formula_changes_sign_2_floats_from_its_triple_root(c):
    """At the level 0, the Forrester formula has the correct sign 2 floats on each side of its triple root."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number((2, 15, 6)).build_candidate((0.0, 0.1, 0.5))
    root = 1.0 / 3.0 + c

    # --- act / assert -----------------
    assert candidate.xc_fun(root - 2.0 * math.ulp(root), c) < 0.0
    assert candidate.xc_fun(root + 2.0 * math.ulp(root), c) > 0.0


# ==================================================================================================
#  Number of roots
# ==================================================================================================
def test_schwefel_formula_has_2n_minus_1_roots_at_a_level_below_every_crest():
    """At ``c = 0`` and a level below every crest, the Schwefel formula changes sign ``2*n - 1`` times."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 15, 2))
    # only n up to 64, which keeps the test fast, and only levels below the first crest
    candidates = [
        candidate
        for candidate in load_fixed_test_problems(formula)
        if candidate.id.param_values[0] <= 64.0 and candidate.id.param_values[1] <= 16.0
    ]

    # --- act / assert -----------------
    assert len(candidates) > 0
    for candidate in candidates:
        n = int(candidate.id.param_values[0])
        # the sine is alternately -1, next to a crest, and 1, between 2 crests, so f changes sign between neighbors
        x_values = [0.0, *(((k - 0.5) * math.pi) ** 2 for k in range(2, 2 * n)), candidate.b]
        is_positive_per_x = [candidate.xc_fun(x, 0.0) > 0.0 for x in x_values]
        n_sign_changes = sum(1 for before, after in itertools.pairwise(is_positive_per_x) if before != after)
        assert n_sign_changes == 2 * n - 1, candidate.id


# Each entry holds a formula's number, the index of 1 of its recipes, and the number of roots of that recipe's test
# problems at ``c = 0``.
_ROOT_COUNTS = [
    pytest.param((2, 15, 1), 0, 1, id="ackley_next_to_the_cusp"),
    pytest.param((2, 15, 5), 0, 1, id="rastrigin_next_to_the_minimum"),
    pytest.param((2, 15, 6), 0, 1, id="forrester_at_the_triple_root"),
    pytest.param((2, 15, 6), 1, 1, id="forrester_next_to_the_triple_root"),
    pytest.param((2, 15, 6), 2, 3, id="forrester_with_3_roots"),
    pytest.param((2, 15, 7), 0, 1, id="levy_next_to_the_minimum"),
    pytest.param((2, 15, 8), 0, 1, id="shubert_within_1_period"),
    pytest.param((2, 15, 9), 0, 1, id="michalewicz_deep_level"),
    pytest.param((2, 15, 9), 1, 1, id="michalewicz_next_to_the_flat_part"),
    pytest.param((2, 15, 9), 2, 1, id="michalewicz_right_of_the_valley"),
    pytest.param((2, 15, 10), 0, 1, id="styblinski_tang_next_to_the_lowest_minimum"),
    pytest.param((2, 15, 10), 1, 1, id="styblinski_tang_above_the_local_maximum"),
]


@pytest.mark.parametrize("formula_number, i_recipe, n_roots", _ROOT_COUNTS)
def test_recipe_gives_the_number_of_roots_that_its_docstring_states(formula_number, i_recipe, n_roots):
    """At ``c = 0``, every test problem of the recipe changes sign `n_roots` times at x-values 1/400 apart."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    param_tuples = formula.build_param_tuples(formula.recipes()[i_recipe])

    # --- act / assert -----------------
    for candidate in (formula.build_candidate(param_values) for param_values in param_tuples):
        # where the interval reaches beyond x = 8, the function lies above these recipes' levels there
        x_end = min(candidate.b, 8.0)
        n_steps = math.ceil(400 * (x_end - candidate.a))
        # the x-values lie halfway between the multiples of the step, so that none is a root at a round x-value
        x_values = [candidate.a + (i + 0.5) * (x_end - candidate.a) / n_steps for i in range(n_steps)]
        is_positive_per_x = [candidate.xc_fun(x, 0.0) > 0.0 for x in (candidate.a, *x_values, x_end)]
        n_sign_changes = sum(1 for before, after in itertools.pairwise(is_positive_per_x) if before != after)
        assert n_sign_changes == n_roots, candidate.id


@pytest.mark.parametrize("d, n_roots_per_period", [(4.3, 2), (4.4, 4), (10.4, 12), (15.6, 12)])
def test_shubert_level_has_the_number_of_roots_per_period_that_its_docstring_states(d, n_roots_per_period):
    """At ``c = 0``, the Shubert function crosses a level `n_roots_per_period` times in each period if that level lies
    `d` above the function's lowest value."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number((2, 15, 8)).build_candidate((3.0, d, 0.5))
    n_steps_per_period = 1000
    x_values = [candidate.a + i * 2.0 * math.pi / n_steps_per_period for i in range(3 * n_steps_per_period + 1)]

    # --- act --------------------------
    is_positive_per_x = [candidate.xc_fun(x, 0.0) > 0.0 for x in x_values]
    n_sign_changes = sum(1 for before, after in itertools.pairwise(is_positive_per_x) if before != after)

    # --- assert -----------------------
    assert n_sign_changes == 3 * n_roots_per_period


def test_styblinski_tang_level_below_the_local_maximum_has_3_roots():
    """At ``c = 0``, every test problem of the recipe with a level below the local maximum changes sign between the
    lowest minimum, the local maximum, the higher minimum and the upper bound."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 15, 10))
    param_tuples = formula.build_param_tuples(formula.recipes()[2])
    candidates = [formula.build_candidate(param_values) for param_values in param_tuples]
    local_maximum_x, higher_minimum_x = (float(_mpmath_styblinski_tang_stationary_x(x)) for x in (0.16, 2.7))

    # --- act / assert -----------------
    assert len(candidates) > 0
    for candidate in candidates:
        x_values = (candidate.a, local_maximum_x, higher_minimum_x, candidate.b)
        assert [candidate.xc_fun(x, 0.0) > 0.0 for x in x_values] == [False, True, False, True], candidate.id
