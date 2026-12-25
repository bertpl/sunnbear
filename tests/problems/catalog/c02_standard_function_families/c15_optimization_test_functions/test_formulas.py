"""The formulas of the optimization test functions agree with the functions as usually written, computed by mpmath, and
keep their precision next to a root at a very low level."""

import itertools
import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

# mpmath computes the reference values with this many decimal digits.
_MPMATH_DIGITS = 50


# ==================================================================================================
#  The functions as usually written
# ==================================================================================================
def _mpmath_ackley_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Ackley function in 1 dimension, as usually written."""
    trend_part = -20 * mpmath.exp(-mpmath.mpf(1) / 5 * abs(x))
    return trend_part - mpmath.exp(mpmath.cos(2 * mpmath.pi * x)) + 20 + mpmath.e


def _mpmath_schwefel_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Schwefel function in 1 dimension, as usually written, without its constant."""
    return -x * mpmath.sin(mpmath.sqrt(abs(x)))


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


# Each entry holds a formula's number, its function as usually written, a parameter tuple, and x-values without c. At
# the first tuple of a function that is 0 at its minimum, the level is so low that f is close to the function itself, so
# that the relative tolerance checks the function's own precision next to the minimum.
_VALUES = [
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
]


@pytest.mark.parametrize("formula_number, mpmath_function, param_values, x_values", _VALUES)
@pytest.mark.parametrize("c", [0.0, 0.125])
def test_formula_agrees_with_the_function_as_usually_written(
    formula_number, mpmath_function, param_values, x_values, c
):
    """The formula is within a relative 1e-12 of ``F(x - c) - d``, with ``F`` computed by mpmath."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidate = formula.build_candidate(param_values)
    d = param_values[formula.param_names.index("d")]

    # --- act / assert -----------------
    for x in (x_value + c for x_value in x_values):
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
            expected = float(_mpmath_schwefel_function(u) - mpmath.mpf(d))
        assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), x


# ==================================================================================================
#  Next to a root
# ==================================================================================================
# Each entry holds a formula's number, its function as usually written, and an estimate of its lowest root as a function
# of a low level ``d``, from the function's slope or curvature at 0.
_FUNCTIONS_WITH_MINIMUM_AT_0 = [
    pytest.param((2, 15, 1), _mpmath_ackley_function, lambda d: d / 4, id="ackley"),
    pytest.param((2, 15, 3), _mpmath_griewank_function, lambda d: mpmath.sqrt(2 * d), id="griewank"),
    pytest.param(
        (2, 15, 5), _mpmath_rastrigin_function, lambda d: mpmath.sqrt(d / (1 + 20 * mpmath.pi**2)), id="rastrigin"
    ),
]


@pytest.mark.parametrize("formula_number, mpmath_function, root_estimate", _FUNCTIONS_WITH_MINIMUM_AT_0)
@pytest.mark.parametrize("d", [2.0**-40, 2.0**-20, 2.0**-10])
def test_formula_changes_sign_next_to_its_root_at_a_low_level(formula_number, mpmath_function, root_estimate, d):
    """At a relative distance of 1e-14 on each side of its lowest root, the formula has its sign of that side.

    As usually written, the functions of Ackley, Griewank and Rastrigin subtract values far larger than such a level, so
    in float64 their sign would be rounding noise there.
    """
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate((d, 64.0))
    with mpmath.workdps(_MPMATH_DIGITS):
        root = float(mpmath.findroot(lambda x: mpmath_function(x) - d, root_estimate(mpmath.mpf(d))))

    # --- act / assert -----------------
    assert candidate.xc_fun(root * (1.0 - 1e-14), 0.0) < 0.0
    assert candidate.xc_fun(root * (1.0 + 1e-14), 0.0) > 0.0


@pytest.mark.parametrize("c", [0.0, 2.0**-30, 0.01, -0.01])
def test_forrester_formula_changes_sign_2_floats_from_its_triple_root(c):
    """At the level 0, the Forrester formula is negative 2 floats below its triple root at ``1/3 + c`` and positive 2
    floats above it, although it is of the order of 1e-46 there."""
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
    """At ``c = 0`` and a level of at most 16, the Schwefel formula is positive where the sine is -1, next to each of
    its ``n`` crests, and negative at 0 and where the sine is 1, between 2 crests, so it has ``2*n - 1`` roots.

    The test covers the candidates with ``n`` up to 64, which keeps it fast.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 15, 2))
    candidates = [
        candidate
        for candidate in formula.build_all_candidates()
        if candidate.id.param_values[0] <= 64.0 and candidate.id.param_values[1] <= 16.0
    ]

    # --- act / assert -----------------
    assert len(candidates) > 0
    for candidate in candidates:
        n = int(candidate.id.param_values[0])
        x_values = [0.0, *(((k - 0.5) * math.pi) ** 2 for k in range(2, 2 * n)), candidate.b]
        signs = [candidate.xc_fun(x, 0.0) > 0.0 for x in x_values]
        n_changes = sum(1 for sign_before, sign_after in itertools.pairwise(signs) if sign_before != sign_after)
        assert n_changes == 2 * n - 1, candidate.id


# Each entry holds a formula's number, the index of 1 of its recipes, and the number of roots of that recipe's test
# problems at ``c = 0``.
_ROOT_COUNTS = [
    pytest.param((2, 15, 1), 0, 1, id="ackley_next_to_the_cusp"),
    pytest.param((2, 15, 5), 0, 1, id="rastrigin_next_to_the_minimum"),
    pytest.param((2, 15, 6), 0, 1, id="forrester_at_the_triple_root"),
    pytest.param((2, 15, 6), 1, 1, id="forrester_next_to_the_triple_root"),
    pytest.param((2, 15, 6), 2, 3, id="forrester_with_3_roots"),
]


@pytest.mark.parametrize("formula_number, i_recipe, n_roots", _ROOT_COUNTS)
def test_recipe_gives_the_number_of_roots_that_its_docstring_states(formula_number, i_recipe, n_roots):
    """At ``c = 0``, every test problem of the recipe changes sign `n_roots` times at x-values 1/400 apart.

    Beyond ``x = 8``, the trends of Ackley's and Rastrigin's functions lie far above these recipes' levels, so the test
    stops there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    tuples = [t for t in formula.recipes()[i_recipe].tuples() if formula.is_param_tuple_valid(*t)]

    # --- act / assert -----------------
    for candidate in (formula.build_candidate(param_values) for param_values in tuples):
        upper = min(candidate.b, 8.0)
        n_steps = math.ceil(400 * (upper - candidate.a))
        # the x-values lie halfway between the multiples of the step, so that none is a root at a round x-value
        x_values = [candidate.a + (i + 0.5) * (upper - candidate.a) / n_steps for i in range(n_steps)]
        signs = [candidate.xc_fun(x, 0.0) > 0.0 for x in (candidate.a, *x_values, upper)]
        n_changes = sum(1 for sign_before, sign_after in itertools.pairwise(signs) if sign_before != sign_after)
        assert n_changes == n_roots, candidate.id
