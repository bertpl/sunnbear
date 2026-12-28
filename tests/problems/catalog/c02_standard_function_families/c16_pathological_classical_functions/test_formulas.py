"""These tests cover what the formulas of the pathological classical functions add to their test cases:

- that every formula shifts x by ``c`` itself, bit for bit, which `follows_effect_of_c` cannot judge for the rough
  formulas;
- the sums of `WeierstrassFunction`, `RiemannNonDifferentiableFunction` and `TakagiLandsbergFunction` against mpmath,
  their symmetries, the known values of `TakagiLandsbergFunction`, and that f is not exactly 0 throughout any band
  around their roots;
- that `CantorFunction`, `MinkowskiQuestionMarkFunction` and `SalemSingularFunction` increase, their functional
  equations, symmetries and known values, their agreement with exact arithmetic, and how f avoids exact zeros next to
  the root; and that half the derivative of `SalemSingularFunction` with respect to ``q``, at ``q = 1/2``, is the
  blancmange curve;
- that `Chirp`, `LogPeriodicOscillation` and `NonAnalyticSmoothFunction` at ``d = 0`` are odd, the roots that the
  docstrings give, the classical oscillations that the chirp holds, and the bands where f is its level or its tiny
  linear term alone;
- the sum of `PompeiuFunction` against mpmath, the order of its rationals and its vertical tangents;
- `VolterraFunction` against its construction in exact arithmetic, and that its construction can stop after 20 steps.
"""

import itertools
import math
import random
import sys
from fractions import Fraction

import mpmath
import numpy as np
import pytest

from sunnbear._core.problems.core import FormulaRegistry, ParamNotation, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentationRegistry, ShiftsXOrY
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE
from tests.problems.helpers.rough_formulas import ROUGH_FORMULA_NUMBERS

# mpmath computes the reference values with this many decimal digits.
MPMATH_DIGITS = 50


# ==================================================================================================
#  Every formula
# ==================================================================================================
_FAMILY_FORMULAS = [formula for formula in FormulaRegistry.formulas() if formula.number[:2] == (2, 16)]


@pytest.mark.parametrize("formula", _FAMILY_FORMULAS, ids=[formula.label for formula in _FAMILY_FORMULAS])
def test_c_shifts_x_by_c_itself(formula):
    """At every candidate, ``f(x, c)`` equals ``f(x - c, 0)`` bit for bit, at x-values across the interval and values
    of ``c`` in ``[-0.1, 0.1]``, so the formula shifts x by ``c`` itself, as its `effect_of_c` says."""
    # --- arrange ----------------------
    candidates = formula.build_all_candidates()

    # --- act / assert -----------------
    presentation = FormulaPresentationRegistry.presentation_of(formula)
    assert presentation.effect_of_c == ShiftsXOrY(x_shift_per_unit_of_c=1.0)
    for candidate in candidates:
        for x in np.linspace(candidate.a, candidate.b, 11):
            for c in (-0.1, -0.01, 0.0, 0.003, 0.1):
                assert candidate.xc_fun(float(x), c) == candidate.xc_fun(float(x) - c, 0.0), (candidate.id, x, c)


def test_the_test_of_the_shift_covers_every_rough_formula():
    """`test_c_shifts_x_by_c_itself` covers every formula of `ROUGH_FORMULA_NUMBERS`; the catalog's test of how a
    formula applies ``c`` skips those formulas."""
    # --- act --------------------------
    formula_numbers = {formula.number for formula in _FAMILY_FORMULAS}

    # --- assert -----------------------
    assert formula_numbers >= ROUGH_FORMULA_NUMBERS


# ==================================================================================================
#  Weierstrass function
# ==================================================================================================
@pytest.mark.parametrize("n, alpha", [(1, 0.5), (8, 0.5), (26, 0.5), (26, 1.0), (26, 1.5)])
def test_weierstrass_function_agrees_with_mpmath(n, alpha):
    """`WeierstrassFunction` agrees with its sum computed by mpmath, to within 1e-9 of the sum of its weights.

    The tolerance covers the rounding of ``pi*3^k*u``, whose argument reaches about 1e12 at 26 terms.
    """
    # --- arrange ----------------------
    weierstrass = FormulaRegistry.formula_from_number((2, 16, 1)).bind_xc_fun((float(n), alpha))
    sum_of_weights = sum(3.0 ** (-alpha * k) for k in range(n))

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for x in (0.0, 0.1, 0.25, 0.4, 0.5, 0.77, 1.0):
            u = mpmath.mpf(x)
            expected = float(mpmath.fsum(mpmath.mpf(3) ** (-alpha * k) * mpmath.cospi(3**k * u) for k in range(n)))
            assert weierstrass(x, 0.0) == pytest.approx(expected, rel=0.0, abs=1e-9 * sum_of_weights), x


@pytest.mark.parametrize("n, alpha", [(1, 0.5), (5, 0.5), (26, 0.5), (26, 1.0)])
def test_weierstrass_function_is_odd_about_one_half(n, alpha):
    """``W(1 - u) = -W(u)``, so the interval ``[0, 1]`` runs from ``W(0)``, the maximum, to ``W(1) = -W(0)``."""
    # --- arrange ----------------------
    weierstrass = FormulaRegistry.formula_from_number((2, 16, 1)).bind_xc_fun((float(n), alpha))

    # --- act / assert -----------------
    for u in (0.0, 0.125, 0.3, 0.49):
        assert weierstrass(1.0 - u, 0.0) == pytest.approx(-weierstrass(u, 0.0), rel=0.0, abs=1e-9), u


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6])
def test_weierstrass_function_at_alpha_1_has_slope_0_at_one_half_for_an_even_n(n):
    """At ``alpha = 1``, the terms' slopes at the root 1/2 are ``-pi`` and ``pi`` in turn, so the slope there is 0 for
    an even ``n`` and ``-pi`` for an odd ``n``, as the recipes' docstring says."""
    # --- arrange ----------------------
    weierstrass = FormulaRegistry.formula_from_number((2, 16, 1)).bind_xc_fun((float(n), 1.0))
    h = 1e-7

    # --- act --------------------------
    slope = (weierstrass(0.5 + h, 0.0) - weierstrass(0.5 - h, 0.0)) / (2.0 * h)

    # --- assert -----------------------
    expected_slope = 0.0 if n % 2 == 0 else -math.pi
    assert slope == pytest.approx(expected_slope, abs=1e-5)


# ==================================================================================================
#  Riemann non-differentiable function
# ==================================================================================================
@pytest.mark.parametrize("n", [1, 7, 64, 1024])
def test_riemann_non_differentiable_function_agrees_with_mpmath(n):
    """`RiemannNonDifferentiableFunction` at ``d = 0`` agrees with its sum computed by mpmath, to within a relative
    1e-12."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number((2, 16, 2)).build_candidate((float(n), 0.0))

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for x in (-0.4, -0.01, 1e-6, 0.03, 0.25, 0.5):
            pi_u = mpmath.pi * mpmath.mpf(x)
            expected = float(mpmath.fsum(mpmath.sin(k * k * pi_u) / (k * k) for k in range(1, n + 1)))
            assert candidate.xc_fun(x, 0.0) == pytest.approx(expected, rel=1e-12, abs=1e-13), x


def test_riemann_non_differentiable_function_at_level_0_has_1_root():
    """At ``d = 0`` and ``c = 0``, every candidate of `RiemannNonDifferentiableFunction` is negative on
    ``[-1/2, 0)`` and positive on ``(0, 1/2]``, at x-values 0.005 apart, and largest at 1/2, so its 1 root lies at 0."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 2))
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[1] == 0.0]
    x_values = [0.005 * i for i in range(1, 100)]

    # --- act / assert -----------------
    assert len(candidates) == 96
    for candidate in candidates:
        value_at_one_half = candidate.xc_fun(0.5, 0.0)
        assert all(0.0 < candidate.xc_fun(x, 0.0) <= value_at_one_half for x in x_values), candidate.id
        assert all(candidate.xc_fun(-x, 0.0) < 0.0 for x in x_values), candidate.id


@pytest.mark.parametrize("n", [1, 2, 3, 10, 1024, 4096])
def test_riemann_non_differentiable_function_bounds_d_by_its_value_at_one_half(n):
    """``R(1/2)`` is the sum of ``1/k^2`` over the odd ``k <= n``, and `check_param_tuple_validity` accepts every ``d``
    below
    it and no ``d`` at or above it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 2))
    sum_over_odd_k = math.fsum(1.0 / (k * k) for k in range(1, n + 1, 2))

    # --- act --------------------------
    value_at_one_half = formula.bind_xc_fun((float(n), 0.0))(0.5, 0.0)

    # --- assert -----------------------
    assert value_at_one_half == pytest.approx(sum_over_odd_k, rel=1e-12, abs=0.0)
    assert formula.check_param_tuple_validity(float(n), math.nextafter(sum_over_odd_k, 0.0))
    assert not formula.check_param_tuple_validity(float(n), sum_over_odd_k)


# ==================================================================================================
#  Takagi-Landsberg function
# ==================================================================================================
# Several tests bind the formula at d = 0, a level that the formula's conditions leave out.


# In each base, n is the largest that the recipes give it; base 2 also takes the smallest n and the lowest and highest
# alpha of the recipes.
@pytest.mark.parametrize(
    "n, r, alpha", [(1, 2, 1.0), (41, 2, 0.5), (41, 2, 1.0), (41, 2, 2.0), (26, 3, 1.0), (13, 10, 1.0), (10, 20, 1.0)]
)
def test_takagi_landsberg_function_agrees_with_mpmath(n, r, alpha):
    """`TakagiLandsbergFunction` agrees with its sum computed by mpmath, to within 1e-14.

    In a base other than 2, ``r^k*u`` rounds by up to about ``r^k*u`` times the float64 epsilon. The recipes use such
    a base only at ``alpha = 1``, where the weight ``r^-k`` scales that error back down to about ``u`` times the
    epsilon per term, so the sum stays within 1e-14.
    """
    # --- arrange ----------------------
    takagi_landsberg = FormulaRegistry.formula_from_number((2, 16, 3)).bind_xc_fun((float(n), float(r), alpha, 0.0))

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for x in (0.0, 0.01, 0.1, 0.123456789, 0.25, 1.0 / 3.0, 0.4, 0.5):
            u = mpmath.mpf(x)
            expected = float(
                mpmath.fsum(
                    mpmath.mpf(r) ** (-alpha * k) * abs(r**k * u - mpmath.floor(r**k * u + mpmath.mpf(0.5)))
                    for k in range(n)
                )
            )
            assert takagi_landsberg(x, 0.0) == pytest.approx(expected, rel=0.0, abs=1e-14), x


# Each entry holds an x-value and the value of the blancmange curve there.
BLANCMANGE_VALUES = [
    pytest.param(0.25, 0.5, id="one_quarter"),
    pytest.param(1.0 / 6.0, 0.5, id="one_sixth"),
    pytest.param(1.0 / 3.0, 2.0 / 3.0, id="one_third"),
    pytest.param(0.5, 0.5, id="one_half"),
]


@pytest.mark.parametrize("u, expected", BLANCMANGE_VALUES)
def test_takagi_landsberg_function_in_base_2_at_alpha_1_is_the_blancmange_curve(u, expected):
    """At ``r = 2``, ``alpha = 1`` and ``n = 41``, as in the sweep of ``d``, the series gives the blancmange curve's
    known values to within 1e-12; the terms beyond the 41st add less than ``2^-40``."""
    # --- arrange ----------------------
    blancmange = FormulaRegistry.formula_from_number((2, 16, 3)).bind_xc_fun((41.0, 2.0, 1.0, 0.0))

    # --- act / assert -----------------
    assert blancmange(u, 0.0) == pytest.approx(expected, rel=0.0, abs=1e-12)


def test_takagi_landsberg_function_in_base_2_at_alpha_2_is_a_parabola():
    """At ``r = 2`` and ``alpha = 2``, the 41 terms give ``2*u*(1 - u)`` on ``[0, 1]``, to within 1e-15."""
    # --- arrange ----------------------
    takagi_landsberg = FormulaRegistry.formula_from_number((2, 16, 3)).bind_xc_fun((41.0, 2.0, 2.0, 0.0))

    # --- act / assert -----------------
    for u in (0.0, 0.01, 0.1, 0.2, 0.25, 1.0 / 3.0, 0.45, 0.5, 0.7, 0.99, 1.0):
        assert takagi_landsberg(u, 0.0) == pytest.approx(2.0 * u * (1.0 - u), rel=0.0, abs=1e-15), u


@pytest.mark.parametrize("n, r", [(41, 2), (26, 3), (13, 10), (10, 20)])
def test_takagi_landsberg_function_is_even_and_1_periodic(n, r):
    """At ``alpha = 1`` in several bases, ``T(-u) = T(u)`` and ``T(u + 1) = T(u)`` to within 1e-13, the rounding of
    ``u + 1`` and of the terms."""
    # --- arrange ----------------------
    takagi_landsberg = FormulaRegistry.formula_from_number((2, 16, 3)).bind_xc_fun((float(n), float(r), 1.0, 0.0))

    # --- act / assert -----------------
    for u in (0.01, 0.1, 0.123456789, 0.3, 0.45):
        assert takagi_landsberg(-u, 0.0) == pytest.approx(takagi_landsberg(u, 0.0), rel=0.0, abs=1e-13), u
        assert takagi_landsberg(u + 1.0, 0.0) == pytest.approx(takagi_landsberg(u, 0.0), rel=0.0, abs=1e-13), u


def test_takagi_landsberg_function_at_one_half_is_one_half_in_an_even_base_and_more_in_an_odd_base():
    """In the sweep of ``r``, ``T(1/2)`` is exactly 1/2 for an even ``r``, and ``(1/2)*sum(k = 0 … n-1) r^-k`` for an
    odd ``r``, so f, whose level lies below 1/2, is positive at the upper bound at ``c = 0``."""
    # --- arrange ----------------------
    level = 10.0**-0.5
    formula = FormulaRegistry.formula_from_number((2, 16, 3))
    candidates = [
        candidate
        for candidate in formula.build_all_candidates()
        if candidate.id.param_values[2] == 1.0 and candidate.id.param_values[3] == level
    ]

    # --- act / assert -----------------
    for candidate in candidates:
        n, r, _, _ = candidate.id.param_values
        value_at_one_half = formula.bind_xc_fun((n, r, 1.0, 0.0))(0.5, 0.0)
        if r % 2 == 0:
            assert value_at_one_half == 0.5, candidate.id
        else:
            expected = 0.5 * math.fsum(r**-k for k in range(int(n)))
            assert value_at_one_half == pytest.approx(expected, rel=1e-15, abs=0.0), candidate.id
        assert candidate.xc_fun(0.5, 0.0) > 0.0, candidate.id


def test_takagi_landsberg_sweep_of_r_takes_the_largest_n_per_base():
    """The table of the sweep of ``r`` holds the bases 2 to 20, each with the largest ``n`` for which
    ``r^(n - 1) <= 2^40``, and the table's row at ``r = 2`` is a tuple of the sweep of ``d``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 3))
    (table,) = [recipe for recipe in formula.recipes() if isinstance(recipe, ParamTable)]

    # --- act --------------------------
    rows = list(table.tuples())

    # --- assert -----------------------
    assert [r for _, r, _, _ in rows] == [float(r) for r in range(2, 21)]
    for n, r, _, _ in rows:
        assert int(r) ** (int(n) - 1) <= 2**40 < int(r) ** int(n), (n, r)
    assert rows[0] == (41.0, 2.0, 1.0, ParamNotation.POW10.build_value_from_argument(-0.5))


# ==================================================================================================
#  Roots without a band of exact zeros
# ==================================================================================================
# Each entry holds a formula's number, and which of its candidates the test checks, as a function of the parameter
# values: the candidates of the Riemann function at d = 0 have their root at 0, the first midpoint, so the test leaves
# them out.
FORMULA_NUMBERS_WITHOUT_A_BAND_OF_EXACT_ZEROS = [
    pytest.param((2, 16, 2), lambda param_values: param_values[1] > 0.0, id="riemann_non_differentiable_function"),
    pytest.param((2, 16, 3), lambda param_values: True, id="takagi_landsberg_function"),
]


@pytest.mark.parametrize("formula_number, is_checked", FORMULA_NUMBERS_WITHOUT_A_BAND_OF_EXACT_ZEROS)
def test_bisection_meets_no_exact_zero_of_f(formula_number, is_checked):
    """At ``c = 0``, bisection's 40 midpoints never make f exactly 0, so no band of exact zeros around a root is as
    wide as the interval that bisection leaves, and the formula needs no tiny linear term."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidates = [candidate for candidate in formula.build_all_candidates() if is_checked(candidate.id.param_values)]

    # --- act / assert -----------------
    for candidate in candidates:
        lower, upper = candidate.a, candidate.b
        is_negative_at_lower = candidate.xc_fun(lower, 0.0) < 0.0
        for _ in range(40):
            midpoint = 0.5 * (lower + upper)
            value = candidate.xc_fun(midpoint, 0.0)
            assert value != 0.0, (candidate.id, midpoint)
            if (value < 0.0) == is_negative_at_lower:
                lower = midpoint
            else:
                upper = midpoint


# ==================================================================================================
#  Singular functions
# ==================================================================================================
# Each entry holds the number of a formula whose function is increasing on its interval.
INCREASING_FORMULA_NUMBERS = [
    pytest.param((2, 16, 4), id="cantor_function"),
    pytest.param((2, 16, 5), id="minkowski_question_mark_function"),
    pytest.param((2, 16, 6), id="salem_singular_function"),
]


@pytest.mark.parametrize("formula_number", INCREASING_FORMULA_NUMBERS)
def test_singular_functions_increase_and_change_sign_once(formula_number):
    """At ``c = 0``, every candidate is negative at its lower bound, positive at its upper bound, and nondecreasing at
    x-values across its interval, so it changes sign once.

    Summing from ``-d`` can make a value 1 ulp smaller than the value at the x-value before it, next to a rational
    where the function is flat, so the test allows a decrease of 1e-15.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        values = [candidate.xc_fun(float(x), 0.0) for x in np.linspace(candidate.a, candidate.b, 1001)]
        assert values[0] < 0.0 < values[-1], candidate.id
        assert all(value_before <= value + 1e-15 for value_before, value in itertools.pairwise(values)), candidate.id


# ==================================================================================================
#  Cantor function
# ==================================================================================================
# Several tests bind the formula at y0 = 0 and d = 0, a level that the formula's conditions leave out.


def _cantor_function_in_exact_arithmetic(u, n):
    """Return ``C_n(u)`` for a `Fraction` ``u``, from the ternary digits of its fractional part."""
    whole = math.floor(u)
    t = u - whole
    total = Fraction(0)
    scale = Fraction(1, 2)
    for _ in range(n):
        t *= 3
        digit = math.floor(t)
        t -= digit
        if digit == 1:
            return whole + total + scale
        elif digit == 2:
            total += scale
        scale /= 2
    return whole + total + 2 * scale * t


@pytest.mark.parametrize("n", [1, 2, 7, 25])
def test_cantor_function_is_self_similar_and_symmetric(n):
    """At the dyadic x-values ``k/2^12``, ``C_n(u/3) = C_(n-1)(u)/2`` and ``C_n(1 - u) = 1 - C_n(u)`` hold exactly."""
    # --- arrange ----------------------
    cantor_n = FormulaRegistry.formula_from_number((2, 16, 4)).bind_xc_fun((float(n), 0.0, 0.0))
    cantor_n_minus_1 = FormulaRegistry.formula_from_number((2, 16, 4)).bind_xc_fun((float(n - 1), 0.0, 0.0))

    # --- act / assert -----------------
    for k in range(0, 2**12 + 1, 7):
        u = k / 2**12
        assert cantor_n(1.0 - u, 0.0) == 1.0 - cantor_n(u, 0.0), u
        if 3 * k <= 2**12:
            assert cantor_n(u, 0.0) == 0.5 * cantor_n_minus_1(3.0 * u, 0.0), u


def test_cantor_function_takes_its_known_values():
    """``C_n(1/2) = 1/2`` at every ``n`` of the recipes, and ``C_25(1/4)`` lies within ``2^-25`` of ``C(1/4) = 1/3``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 4))

    # --- act / assert -----------------
    for n in range(1, 26):
        assert formula.bind_xc_fun((float(n), 0.0, 0.0))(0.5, 0.0) == 0.5, n
    assert formula.bind_xc_fun((25.0, 0.0, 0.0))(0.25, 0.0) == pytest.approx(1.0 / 3.0, abs=2.0**-25)


@pytest.mark.parametrize("n", [1, 7, 25, 33])
def test_cantor_function_agrees_with_its_construction_in_exact_arithmetic(n):
    """At random x-values, some below ``2^-8``, and at ``c`` that shifts ``u`` below 0, ``C_n`` agrees with its
    construction in exact arithmetic to within 1e-15."""
    # --- arrange ----------------------
    cantor_n = FormulaRegistry.formula_from_number((2, 16, 4)).bind_xc_fun((float(n), 0.0, 0.0))
    rng = random.Random(n)
    u_values = [rng.random() for _ in range(200)] + [2.0 ** -rng.uniform(8.0, 30.0) for _ in range(50)]
    u_values += [-rng.random() for _ in range(50)]

    # --- act / assert -----------------
    for u in u_values:
        expected = float(_cantor_function_in_exact_arithmetic(Fraction(u), n))
        assert cantor_n(u, 0.0) == pytest.approx(expected, rel=0.0, abs=1e-15), u


def test_cantor_function_is_minus_d_on_the_plateau_of_y0():
    """Every candidate with ``y0 = 1/4`` is exactly ``-d`` at x-values across the plateau ``[1/9, 2/9]`` of value 1/4,
    because ``y0`` is subtracted before ``d``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 4))
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[1] == 0.25]
    x_values = np.linspace(1.0 / 9.0 + 1e-12, 2.0 / 9.0 - 1e-12, 101)

    # --- act / assert -----------------
    # the sweep of d at y0 = 1/4, and its subset, of which 3 tuples lie on that sweep
    assert len(candidates) == 41 + 192 - 3
    for candidate in candidates:
        d = candidate.id.param_values[2]
        assert all(candidate.xc_fun(float(x), 0.0) == -d for x in x_values), candidate.id


# ==================================================================================================
#  Minkowski question-mark function
# ==================================================================================================
def _minkowski_question_mark_function_in_exact_arithmetic(u):
    """Return ``?(u)`` for a `Fraction` ``u``, from the partial quotients of its continued fraction."""
    whole = math.floor(u)
    t = u - whole
    total = Fraction(whole)
    exponent_sum = 0
    sign = 1
    while t != 0:
        inverse = 1 / t
        partial_quotient = math.floor(inverse)
        t = inverse - partial_quotient
        exponent_sum += partial_quotient
        total += sign * Fraction(2) ** (1 - exponent_sum)
        sign = -sign
    return total


def test_minkowski_question_mark_function_takes_its_known_values():
    """``?(1/3) = 1/4``, ``?(2/3) = 3/4``, ``?(1/phi) = 2/3`` and ``?(1/(k + 1)) = 2^-k`` for ``k`` from 1 to 60.

    ``?`` is flat at a rational, so at the float nearest to a rational it is exactly the dyadic value. At ``1/phi``,
    ``?`` is steep: the float nearest to ``1/phi`` lies about 1e-17 from it, which moves ``?`` by about 1e-12.

    The test subtracts a level from each known value, because f is ``?(u) - d`` plus the tiny linear term, and the
    formula's conditions leave out ``d = 0``. The tiny linear term lies below half an ulp of each value here, so it does
    not change them. At ``1/(k + 1)``, where ``?`` is ``2^-k``, the level ``2^-(k + 1)`` leaves the difference
    ``2^-(k + 1)``, which float64 holds exactly.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 5))
    f = formula.bind_xc_fun((0.5,))

    # --- act / assert -----------------
    assert f(1.0 / 3.0, 0.0) == 0.25 - 0.5
    assert f(2.0 / 3.0, 0.0) == 0.75 - 0.5
    assert f(0.5 * (math.sqrt(5.0) - 1.0), 0.0) == pytest.approx(2.0 / 3.0 - 0.5, rel=0.0, abs=1e-11)
    for k in range(1, 61):
        level = 2.0 ** -(k + 1)
        assert formula.bind_xc_fun((level,))(1.0 / (k + 1), 0.0) == 2.0**-k - level, k


def test_minkowski_question_mark_function_is_symmetric_and_odd():
    """``?(1 - u) = 1 - ?(u)`` and ``?(-u) = -?(u)``, to within 1e-15, at random x-values.

    At the level 1/2, where f is ``?(u) - 1/2``, the 2 equations are ``f(1 - u) = -f(u)`` and ``f(-u) = -f(u) - 1``.
    """
    # --- arrange ----------------------
    f = FormulaRegistry.formula_from_number((2, 16, 5)).bind_xc_fun((0.5,))
    rng = random.Random(5)

    # --- act / assert -----------------
    for u in (rng.random() for _ in range(200)):
        assert f(1.0 - u, 0.0) == pytest.approx(-f(u, 0.0), rel=0.0, abs=1e-15), u
        assert f(-u, 0.0) == pytest.approx(-f(u, 0.0) - 1.0, rel=0.0, abs=1e-15), u


def test_minkowski_question_mark_function_agrees_with_its_sum_in_exact_arithmetic():
    """At random x-values at or above ``2^-9``, f at the level 1/2 agrees with ``?(u) - 1/2`` in exact arithmetic to
    within 1e-15."""
    # --- arrange ----------------------
    f = FormulaRegistry.formula_from_number((2, 16, 5)).bind_xc_fun((0.5,))
    rng = random.Random(3)
    u_values = [rng.uniform(2.0**-9, 1.0) for _ in range(200)] + [2.0 ** -rng.uniform(0.0, 9.0) for _ in range(50)]

    # --- act / assert -----------------
    for u in u_values:
        expected = float(_minkowski_question_mark_function_in_exact_arithmetic(Fraction(u)) - Fraction(1, 2))
        assert f(u, 0.0) == pytest.approx(expected, rel=0.0, abs=1e-15), u


# Each entry holds a dyadic level and its root, the rational ?^-1(d), as a float.
DYADIC_LEVELS_AND_ROOTS = [
    pytest.param(0.375, 0.4, id="3/8"),
    pytest.param(0.3125, 0.375, id="5/16"),
    *(pytest.param(2.0**-k, 1.0 / (k + 1), id=f"2^-{k}") for k in (1, 2, 7, 30, 59, 60)),
]


@pytest.mark.parametrize("d, root", DYADIC_LEVELS_AND_ROOTS)
def test_tiny_linear_term_keeps_f_from_0_next_to_the_root_of_a_dyadic_level(d, root):
    """At a dyadic level, f is the tiny linear term alone at the root's float and its 2 neighbors: 0 at the root's
    float, negative below it and positive above it. So the root lies where Conway's box function puts it:
    ``?^-1(3/8) = 2/5``, ``?^-1(5/16) = 3/8`` and ``?^-1(2^-k) = 1/(k + 1)``."""
    # --- arrange ----------------------
    f = FormulaRegistry.formula_from_number((2, 16, 5)).bind_xc_fun((d,))
    below, above = math.nextafter(root, 0.0), math.nextafter(root, 1.0)

    # --- act / assert -----------------
    assert f(below, 0.0) == TINY_LINEAR_TERM_SLOPE * (below - root) < 0.0
    assert f(root, 0.0) == 0.0
    assert f(above, 0.0) == TINY_LINEAR_TERM_SLOPE * (above - root) > 0.0


def test_minkowski_question_mark_function_below_2_to_the_minus_9_stays_below_the_smallest_level():
    """At the smallest valid level, ``2^-511 = ?(2^-9)``, f is exactly 0 at ``2^-9``, and negative and nondecreasing at
    x-values below it, where the formula approximates ``?``; next to ``2^-9``, the approximation is within a relative
    1e-12 of ``2^-511``, so it joins the exact values without a jump."""
    # --- arrange ----------------------
    level = 2.0**-511
    f = FormulaRegistry.formula_from_number((2, 16, 5)).bind_xc_fun((level,))
    x_values = [2.0**-9 * (1.0 - 2.0**-k) for k in range(53, 0, -1)] + [2.0**-9 * 0.5**k for k in range(1, 20)]

    # --- act --------------------------
    values = [f(x, 0.0) for x in x_values]

    # --- assert -----------------------
    assert f(2.0**-9, 0.0) == 0.0
    assert all(value < 0.0 for value in values)
    assert all(value_below <= value for value, value_below in itertools.pairwise(values))
    assert abs(f(math.nextafter(2.0**-9, 0.0), 0.0)) < 1e-12 * level


# ==================================================================================================
#  Salem singular function
# ==================================================================================================
# Several tests bind the formula at d = 0, a level that the formula's conditions leave out.


@pytest.mark.parametrize("q", [0.01, 0.1, 0.25, 0.4, 0.49])
def test_salem_singular_function_satisfies_its_functional_equations(q):
    """``L_q(u/2) = q*L_q(u)`` and ``L_q((1 + u)/2) = q + (1 - q)*L_q(u)``, to within 1e-15, at random dyadic
    x-values with 30 binary digits."""
    # --- arrange ----------------------
    salem_q = FormulaRegistry.formula_from_number((2, 16, 6)).bind_xc_fun((q, 0.0))
    rng = random.Random(6)

    # --- act / assert -----------------
    for u in (rng.randrange(2**30) / 2**30 for _ in range(200)):
        assert salem_q(0.5 * u, 0.0) == pytest.approx(q * salem_q(u, 0.0), rel=0.0, abs=1e-15), u
        assert salem_q(0.5 * (1.0 + u), 0.0) == pytest.approx(q + (1.0 - q) * salem_q(u, 0.0), rel=0.0, abs=1e-15), u


@pytest.mark.parametrize("q", [0.01, 0.25, 0.49])
def test_salem_singular_function_mirrors_at_1_minus_q(q):
    """``L_(1 - q)(u) = 1 - L_q(1 - u)``, to within 1e-15, so ``q`` above 1/2 gives the mirror images of ``q`` below
    it; the test evaluates ``L`` at ``1 - q``, which the formula's conditions leave out."""
    # --- arrange ----------------------
    salem_q = FormulaRegistry.formula_from_number((2, 16, 6)).bind_xc_fun((q, 0.0))
    salem_1_minus_q = FormulaRegistry.formula_from_number((2, 16, 6)).bind_xc_fun((1.0 - q, 0.0))
    rng = random.Random(7)

    # --- act / assert -----------------
    for u in (rng.randrange(2**30) / 2**30 for _ in range(200)):
        assert salem_1_minus_q(u, 0.0) == pytest.approx(1.0 - salem_q(1.0 - u, 0.0), rel=0.0, abs=1e-15), u


def test_salem_singular_function_at_q_one_half_is_the_identity():
    """``L_(1/2)(u) = u`` exactly at random x-values: the sum adds the binary digits of ``u`` back up."""
    # --- arrange ----------------------
    salem_one_half = FormulaRegistry.formula_from_number((2, 16, 6)).bind_xc_fun((0.5, 0.0))
    rng = random.Random(8)

    # --- act / assert -----------------
    for u in (rng.random() for _ in range(200)):
        assert salem_one_half(u, 0.0) == u


def test_salem_singular_function_derivative_in_q_at_q_one_half_is_twice_the_blancmange_curve():
    """Half the central difference quotient in ``q``, ``(L_(1/2 + h)(u) - L_(1/2 - h)(u))/(4*h)``, agrees with the
    blancmange curve, `TakagiLandsbergFunction` at ``r = 2`` and ``alpha = 1``, to within a tolerance that allows for
    the central difference's error, which shrinks as ``h^2``."""
    # --- arrange ----------------------
    h = 1e-4
    salem_formula = FormulaRegistry.formula_from_number((2, 16, 6))
    salem_one_half_plus_h = salem_formula.bind_xc_fun((0.5 + h, 0.0))
    salem_one_half_minus_h = salem_formula.bind_xc_fun((0.5 - h, 0.0))
    blancmange = FormulaRegistry.formula_from_number((2, 16, 3)).bind_xc_fun((41.0, 2.0, 1.0, 0.0))

    # --- act / assert -----------------
    for u in (0.1, 0.2, 0.25, 1.0 / 3.0, 0.4, 0.5, 0.6, 0.75, 0.9, 0.99):
        half_derivative_in_q = (salem_one_half_plus_h(u, 0.0) - salem_one_half_minus_h(u, 0.0)) / (4.0 * h)
        assert half_derivative_in_q == pytest.approx(blancmange(u, 0.0), rel=0.0, abs=1e-7), u


def test_salem_singular_function_is_not_0_next_to_the_root_at_one_half():
    """At ``d = q``, f is exactly 0 at the root 1/2, and not 0 at ``1/2 + 2^-k`` and ``1/2 - 2^-k`` for ``k`` up to 52,
    because f is summed from ``-d``; on the right of 1/2, f shrinks as ``delta^(log2(1/q))``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 6))
    candidates = [
        candidate
        for candidate in formula.build_all_candidates()
        if candidate.id.param_values[0] == candidate.id.param_values[1]
    ]

    # --- act / assert -----------------
    assert len(candidates) == 97
    for candidate in candidates:
        assert candidate.xc_fun(0.5, 0.0) == 0.0, candidate.id
        for k in range(1, 53):
            assert candidate.xc_fun(0.5 + 2.0**-k, 0.0) > 0.0, (candidate.id, k)
            assert candidate.xc_fun(0.5 - 2.0**-k, 0.0) < 0.0, (candidate.id, k)


# ==================================================================================================
#  Odd functions and roots that accumulate at 0
# ==================================================================================================
# Each entry holds a formula's number and a predicate on a candidate's parameter values that selects the odd candidates.
FORMULA_NUMBERS_WITH_ODD_CANDIDATES = [
    pytest.param(
        (2, 16, 2), lambda param_values: param_values[1] == 0.0, id="riemann_non_differentiable_function_at_d_0"
    ),
    pytest.param((2, 16, 7), lambda param_values: True, id="chirp"),
    pytest.param((2, 16, 8), lambda param_values: True, id="log_periodic_oscillation"),
    pytest.param((2, 16, 10), lambda param_values: param_values[1] == 0.0, id="non_analytic_smooth_function_at_d_0"),
]


@pytest.mark.parametrize("formula_number, is_odd", FORMULA_NUMBERS_WITH_ODD_CANDIDATES)
def test_odd_candidates_are_exactly_odd(formula_number, is_odd):
    """At ``c = 0``, ``f(-x) = -f(x)`` exactly at x-values from the bound down to 1e-20, for every candidate whose
    function is odd."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidates = [candidate for candidate in formula.build_all_candidates() if is_odd(candidate.id.param_values)]

    # --- act / assert -----------------
    assert candidates
    for candidate in candidates:
        for x in (1.0, 0.9, 0.5, 0.4999, 0.3, 0.123456789, 0.1, 1e-3, 1e-6, 1e-20):
            assert candidate.xc_fun(-x, 0.0) == -candidate.xc_fun(x, 0.0), (candidate.id, x)


# Each entry holds a formula's number, its positive root of index ``k`` as a function of the parameter values and ``k``,
# and the values of ``k`` that the test checks.
FORMULA_NUMBERS_WITH_ACCUMULATING_ROOTS = [
    pytest.param((2, 16, 7), lambda alpha, beta, k: (k * math.pi) ** (-1.0 / beta), range(1, 5), id="chirp"),
    pytest.param(
        (2, 16, 8),
        lambda alpha, beta, k: math.exp(-(k + 0.5) * math.pi / beta),
        range(4),
        id="log_periodic_oscillation",
    ),
]


@pytest.mark.parametrize("formula_number, root_of_index, ks", FORMULA_NUMBERS_WITH_ACCUMULATING_ROOTS)
def test_roots_are_sign_changes(formula_number, root_of_index, ks):
    """At ``c = 0``, every candidate changes sign across each of its 4 largest positive roots: ``(k*pi)^(-1/beta)`` of
    `Chirp`, ``exp(-(k + 1/2)*pi/beta)`` of `LogPeriodicOscillation`.

    The test evaluates the function a relative 1e-6 below and above each root, much less than the relative distance to
    the next root at every candidate.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        alpha, beta = candidate.id.param_values
        for k in ks:
            r = root_of_index(alpha, beta, k)
            value_below = candidate.xc_fun(r * (1.0 - 1e-6), 0.0)
            value_above = candidate.xc_fun(r * (1.0 + 1e-6), 0.0)
            assert value_below != 0.0, (candidate.id, k)
            assert value_above != 0.0, (candidate.id, k)
            assert math.copysign(1.0, value_below) != math.copysign(1.0, value_above), (candidate.id, k)


# ==================================================================================================
#  Chirp
# ==================================================================================================
# Each entry holds the parameter values of `Chirp` and the classical oscillation that it equals there, apart from the
# tiny linear term.
CLASSICAL_OSCILLATIONS = [
    pytest.param(0.0, 1.0, lambda u: math.sin(1.0 / u), id="sin_of_1_over_u"),
    pytest.param(1.0, 1.0, lambda u: abs(u) * math.sin(1.0 / u), id="abs_u_times_sin_of_1_over_u"),
    pytest.param(2.0, 1.0, lambda u: u**2 * math.sin(1.0 / u), id="u_squared_times_sin_of_1_over_u"),
]


@pytest.mark.parametrize("alpha, beta, oscillation", CLASSICAL_OSCILLATIONS)
def test_chirp_holds_the_classical_oscillations(alpha, beta, oscillation):
    """`Chirp` agrees with the classical oscillations of `CLASSICAL_OSCILLATIONS` to within a relative 1e-12."""
    # --- arrange ----------------------
    chirp = FormulaRegistry.formula_from_number((2, 16, 7)).bind_xc_fun((alpha, beta))

    # --- act / assert -----------------
    for u in (-1.0, -0.7, -0.05, 0.003, 0.4, 1.0):
        assert chirp(u, 0.0) == pytest.approx(oscillation(u), rel=1e-12, abs=0.0), u


def test_chirp_is_its_tiny_linear_term_where_the_phase_overflows():
    """For every candidate of `Chirp` whose band where ``abs(u)^(-beta)`` overflows is wider than bisection's
    resolution, the function on that band is exactly ``TINY_LINEAR_TERM_SLOPE*u``, which is not 0."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 7))
    # bisection's 40 halvings of the interval [-1, 1] leave an interval 2^-39 wide
    resolution_on_the_interval = 2.0**-39
    candidates_and_band_edges = []
    for candidate in formula.build_all_candidates():
        band_edge = sys.float_info.max ** (-1.0 / candidate.id.param_values[1])
        if band_edge > resolution_on_the_interval:
            candidates_and_band_edges.append((candidate, band_edge))

    # --- act / assert -----------------
    assert candidates_and_band_edges
    for candidate, band_edge in candidates_and_band_edges:
        for u in (0.5 * band_edge, 1e-3 * band_edge, -0.5 * band_edge):
            value = candidate.xc_fun(u, 0.0)
            assert value == TINY_LINEAR_TERM_SLOPE * u, (candidate.id, u)
            assert math.copysign(1.0, value) == math.copysign(1.0, u)
            assert value != 0.0


# ==================================================================================================
#  Log-periodic oscillation
# ==================================================================================================
def test_log_periodic_oscillation_is_the_real_part_of_a_complex_power():
    """For ``u > 0``, every candidate of `LogPeriodicOscillation` agrees with the real part of ``u^(alpha + i*beta)``,
    computed by mpmath, to within 1e-10 of the amplitude ``u^alpha``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 8))

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for candidate in formula.build_all_candidates():
            alpha, beta = candidate.id.param_values
            for u in (0.9, 0.5, 0.123, 1e-3, 1e-8):
                expected = float(mpmath.re(mpmath.power(mpmath.mpf(u), mpmath.mpc(alpha, beta))))
                assert candidate.xc_fun(u, 0.0) == pytest.approx(expected, rel=0.0, abs=1e-10 * u**alpha), (
                    candidate.id,
                    u,
                )


def test_log_periodic_oscillation_is_log_periodic():
    """For every candidate of `LogPeriodicOscillation`, ``g(u*exp(-2*pi/beta)) = exp(-2*pi*alpha/beta)*g(u)``, to
    within 1e-9 of the amplitude at ``u*exp(-2*pi/beta)``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 8))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        alpha, beta = candidate.id.param_values
        factor = math.exp(-2.0 * math.pi / beta)
        for u in (0.9, 0.5, -0.3, 0.07):
            scaled_u = u * factor
            expected = factor**alpha * candidate.xc_fun(u, 0.0)
            tolerance = 1e-9 * abs(scaled_u) ** alpha
            assert candidate.xc_fun(scaled_u, 0.0) == pytest.approx(expected, rel=0.0, abs=tolerance), (candidate.id, u)


# ==================================================================================================
#  Pompeiu function
# ==================================================================================================
# `POMPEIU_RATIONALS` holds the 1024 rationals of the Pompeiu function's sum, in lowest terms, sorted by denominator,
# then numerator.
POMPEIU_RATIONALS = sorted(
    {Fraction(numerator, denominator) for denominator in range(2, 60) for numerator in range(1, denominator)},
    key=lambda q: (q.denominator, q.numerator),
)[:1024]


def _pompeiu_function_by_mpmath(x, p):
    """Return ``P(x)``, the sum of ``k^(-p)*cbrt(x - q_k)`` over `POMPEIU_RATIONALS`, computed by mpmath."""
    u = mpmath.mpf(x)
    terms = []
    for k, q in enumerate(POMPEIU_RATIONALS, start=1):
        t = u - mpmath.mpf(q.numerator) / q.denominator
        terms.append(mpmath.mpf(k) ** -p * mpmath.sign(t) * mpmath.cbrt(abs(t)))
    return mpmath.fsum(terms)


@pytest.mark.parametrize("p", [1.1, 2.0, 4.0])
def test_pompeiu_function_agrees_with_mpmath(p):
    """`PompeiuFunction` at ``d = 0`` agrees with its sum computed by mpmath to within 1e-13, at x-values that include
    both bounds and the first rational, 1/2."""
    # --- arrange ----------------------
    pompeiu = FormulaRegistry.formula_from_number((2, 16, 9)).bind_xc_fun((p, 0.0))

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for x in (0.0, 0.1234567, 0.3141, 0.5, 0.7071, 1.0):
            assert pompeiu(x, 0.0) == pytest.approx(float(_pompeiu_function_by_mpmath(x, p)), rel=0.0, abs=1e-13), x


def test_pompeiu_function_weights_the_vertical_tangents_of_the_first_rationals_in_their_order():
    """At ``p = 2``, the vertical tangent at the ``k``-th rational has the weight ``k^-2``: next to it, the difference
    ``P(q_k + h) - P(q_k - h)`` is ``2*k^-2*h^(1/3)`` to within 1e-3, so the first rationals come in the order 1/2,
    1/3, 2/3, 1/4, 3/4, 1/5, 2/5."""
    # --- arrange ----------------------
    pompeiu = FormulaRegistry.formula_from_number((2, 16, 9)).bind_xc_fun((2.0, 0.0))
    first_rationals = [(1, 2), (1, 3), (2, 3), (1, 4), (3, 4), (1, 5), (2, 5)]
    h = 1e-9

    # --- act / assert -----------------
    for k, (numerator, denominator) in enumerate(first_rationals, start=1):
        q = numerator / denominator
        weight = (pompeiu(q + h, 0.0) - pompeiu(q - h, 0.0)) / (2.0 * h ** (1.0 / 3.0))
        assert weight == pytest.approx(k**-2.0, rel=1e-3), (numerator, denominator)


@pytest.mark.parametrize("p", [1.1, 2.0, 4.0])
def test_pompeiu_function_is_strictly_increasing(p):
    """`PompeiuFunction` increases strictly across its interval, at x-values 0.005 apart."""
    # --- arrange ----------------------
    pompeiu = FormulaRegistry.formula_from_number((2, 16, 9)).bind_xc_fun((p, 0.0))

    # --- act --------------------------
    values = [pompeiu(0.005 * i, 0.0) for i in range(201)]

    # --- assert -----------------------
    assert all(value_before < value_after for value_before, value_after in itertools.pairwise(values))


def test_pompeiu_function_has_a_vertical_tangent_at_one_half():
    """At ``p = 2``, the difference quotient of `PompeiuFunction` across 1/2 grows about like ``h^(-2/3)`` as the half
    width ``h`` shrinks: each quotient is more than 10 times the one at a 100 times wider ``h``."""
    # --- arrange ----------------------
    pompeiu = FormulaRegistry.formula_from_number((2, 16, 9)).bind_xc_fun((2.0, 0.0))

    # --- act --------------------------
    quotients = [(pompeiu(0.5 + h, 0.0) - pompeiu(0.5 - h, 0.0)) / (2.0 * h) for h in (1e-2, 1e-4, 1e-6, 1e-8)]

    # --- assert -----------------------
    assert all(10.0 * quotient < next_quotient for quotient, next_quotient in itertools.pairwise(quotients))


@pytest.mark.parametrize("d", [-1.2, -1.12, 0.0, 1.04, 1.18])
def test_pompeiu_function_is_exactly_0_only_within_1e_15_of_its_root(d):
    """At ``p = 2``, `PompeiuFunction` is negative 1e-15 below the root that bisection finds in float64 and positive
    1e-15 above it, so the rounding error of its sum makes it exactly 0 only within 1e-15 of the root; the levels
    include those with the widest such bands among the candidates."""
    # --- arrange ----------------------
    pompeiu = FormulaRegistry.formula_from_number((2, 16, 9)).bind_xc_fun((2.0, d))
    lower, upper = 0.0, 1.0

    # --- act --------------------------
    middle = 0.5 * (lower + upper)
    while middle not in (lower, upper):
        if pompeiu(middle, 0.0) < 0.0:
            lower = middle
        else:
            upper = middle
        middle = 0.5 * (lower + upper)

    # --- assert -----------------------
    assert pompeiu(upper - 1e-15, 0.0) < 0.0 < pompeiu(upper + 1e-15, 0.0)


# ==================================================================================================
#  Non-analytic smooth function
# ==================================================================================================
def test_non_analytic_smooth_function_is_minus_d_or_its_tiny_linear_term_on_its_band():
    """On the band where ``exp(-abs(u)^(-p))`` underflows, at x-values halfway to the band's edge ``746^(-1/p)``,
    `NonAnalyticSmoothFunction` is exactly ``-d`` at a level above 0, and exactly ``TINY_LINEAR_TERM_SLOPE*u``, not 0,
    at ``d = 0``.

    The test covers the candidates whose band reaches beyond 2^-100, so that the term does not underflow; for the
    smallest ``p`` of the recipes, the band is empty in float64.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 10))
    candidates_and_band_edges = []
    for candidate in formula.build_all_candidates():
        band_edge = 746.0 ** (-1.0 / candidate.id.param_values[0])
        if band_edge > 2.0**-100:
            candidates_and_band_edges.append((candidate, band_edge))

    # --- act / assert -----------------
    n_candidates_with_level = n_candidates_without_level = 0
    for candidate, band_edge in candidates_and_band_edges:
        _, d = candidate.id.param_values
        for u in (0.5 * band_edge, -0.5 * band_edge):
            value = candidate.xc_fun(u, 0.0)
            if d > 0.0:
                assert value == -d, (candidate.id, u)
            else:
                assert value == TINY_LINEAR_TERM_SLOPE * u, (candidate.id, u)
                assert value != 0.0, (candidate.id, u)
                assert math.copysign(1.0, value) == math.copysign(1.0, u), (candidate.id, u)
        if d > 0.0:
            n_candidates_with_level += 1
        else:
            n_candidates_without_level += 1
    assert n_candidates_with_level > 0
    assert n_candidates_without_level > 0


# ==================================================================================================
#  Volterra function
# ==================================================================================================
# `VolterraFunction` stops its construction after `N_VOLTERRA_STEPS` steps; the test of the later steps compares it to
# the construction by mpmath after `N_VOLTERRA_REFERENCE_STEPS` steps.
N_VOLTERRA_STEPS = 20
N_VOLTERRA_REFERENCE_STEPS = 26


def _slope_of_t_squared_sin_one_over_t_at_one_over_s(s):
    """Return the slope of ``t^2*sin(1/t)`` at ``t = 1/s``, ``2*sin(s)/s - cos(s)``, which is 0 where
    ``tan(s) = s/2``."""
    return 2 * mpmath.sin(s) / s - mpmath.cos(s)


def _volterra_function_by_mpmath(x, n_steps):
    """Return Volterra's function after `n_steps` steps of its construction at the float `x`, computed with the exact
    ends of the removed intervals and with ``t0`` from mpmath.

    Returns:
        A pair: the value, and the distance ``t`` to the nearer end where the value is ``t^2*sin(1/t)``, else 0.
    """
    position = Fraction(x) % 1
    lower, upper = Fraction(0), Fraction(1)
    for step in range(1, n_steps + 1):
        length = Fraction(1, 4**step)
        middle = (lower + upper) / 2
        left, right = middle - length / 2, middle + length / 2
        if position <= left:
            upper = left
        elif position >= right:
            lower = right
        else:
            # t0 = 1/s, for the smallest s >= 2/length with tan(s) = s/2; such an s lies in each (k*pi, (k + 1/2)*pi)
            s_min = mpmath.mpf(2 * 4**step)
            k = int(mpmath.floor(s_min / mpmath.pi))
            s = mpmath.findroot(
                _slope_of_t_squared_sin_one_over_t_at_one_over_s,
                (k * mpmath.pi, (k + 0.5) * mpmath.pi),
                solver="anderson",
            )
            if s < s_min:
                s = mpmath.findroot(
                    _slope_of_t_squared_sin_one_over_t_at_one_over_s,
                    ((k + 1) * mpmath.pi, (k + 1.5) * mpmath.pi),
                    solver="anderson",
                )
            t0 = 1 / s
            distance = min(position - left, right - position)
            t = mpmath.mpf(distance.numerator) / distance.denominator
            if t > t0:
                return (t0**2 * mpmath.sin(s), mpmath.mpf(0))
            else:
                return (t**2 * mpmath.sin(1 / t), t)
    return (mpmath.mpf(0), mpmath.mpf(0))


def _removed_intervals_toward_0_and_three_eighths(first_step, last_step):
    """Return the exact ends of 2 removed intervals of each step from `first_step` to `last_step`: one in the remaining
    interval that starts at 0, and one in the remaining interval that ends at 3/8, the lower end of the first removed
    interval."""
    removed_intervals = []
    for is_toward_three_eighths in (False, True):
        lower, upper = Fraction(0), Fraction(1)
        for step in range(1, last_step + 1):
            length = Fraction(1, 4**step)
            middle = (lower + upper) / 2
            left, right = middle - length / 2, middle + length / 2
            if step >= first_step:
                removed_intervals.append((left, right))
            if is_toward_three_eighths and step > 1:
                lower = right
            else:
                upper = left
    return removed_intervals


def _x_values_in(removed_intervals):
    """Return 3 floats in each removed interval: 1/3 of its half length from either end, and its middle."""
    return [
        float(end + sign * (right - left) / 6)
        for left, right in removed_intervals
        for end, sign in ((left, 1), (right, -1), ((left + right) / 2, 0))
    ]


def test_volterra_function_agrees_with_its_construction_by_mpmath():
    """At ``d = 0``, `VolterraFunction` agrees with Volterra's function after 20 steps computed with exact interval
    ends and mpmath, at x-values across the interval and in the removed intervals of steps 1 to 20.

    The tolerance is a relative 1e-12, plus 2 terms for the float64 rounding of a large argument of a sine:

    - ``t*2^-52`` where the value is ``t^2*sin(1/t)``: the rounding of ``1/t`` moves ``sin(1/t)`` by up to ``2^-53/t``;
    - 2^-100 on a plateau: the rounding of ``s = 1/t0`` moves ``sin(s)``, at its extremum, by up to about
      ``(s*2^-52)^2/2``, so it moves the plateau's value ``t0^2*sin(s)`` by up to about 2^-105.
    """
    # --- arrange ----------------------
    volterra = FormulaRegistry.formula_from_number((2, 16, 11)).bind_xc_fun((0.0,))
    x_values = [0.005 * i for i in range(101)] + _x_values_in(
        _removed_intervals_toward_0_and_three_eighths(1, N_VOLTERRA_STEPS)
    )

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for x in x_values:
            expected, t = _volterra_function_by_mpmath(x, N_VOLTERRA_STEPS)
            assert abs(volterra(x, 0.0) - expected) <= 1e-12 * abs(expected) + t * 2.0**-52 + 2.0**-100, x


def test_volterra_function_is_0_at_the_ends_of_the_removed_intervals():
    """Volterra's function is exactly 0 at 0, at 1, and at both ends of removed intervals of steps 1 to 20, all of
    which lie on the Smith-Volterra-Cantor set."""
    # --- arrange ----------------------
    volterra = FormulaRegistry.formula_from_number((2, 16, 11)).bind_xc_fun((0.0,))
    ends = [
        float(end)
        for interval in _removed_intervals_toward_0_and_three_eighths(1, N_VOLTERRA_STEPS)
        for end in interval
    ]

    # --- act / assert -----------------
    for x in (0.0, 1.0, *ends):
        assert volterra(x, 0.0) == 0.0, x


@pytest.mark.parametrize("end, direction", [(0.375, 1.0), (0.625, -1.0), (0.15625, 1.0), (0.21875, -1.0)])
def test_volterra_function_is_t_squared_sin_one_over_t_next_to_an_end(end, direction):
    """Within ``t0`` of an end of a removed interval, Volterra's function is ``t^2*sin(1/t)``, with ``t`` the distance
    to that end, to within a relative 1e-12; the ends are those of the removed intervals of steps 1 and 2."""
    # --- arrange ----------------------
    volterra = FormulaRegistry.formula_from_number((2, 16, 11)).bind_xc_fun((0.0,))

    # --- act / assert -----------------
    for offset in (1e-3, 1e-5, 1e-7, 1e-9):
        x = end + direction * offset
        t = abs(x - end)
        assert volterra(x, 0.0) == pytest.approx(t**2 * math.sin(1.0 / t), rel=1e-12, abs=0.0), x


def test_volterra_function_takes_its_lowest_value_at_one_half():
    """Volterra's function is negative at 1/2, and at no x-value 0.00025 apart across the interval below its value
    there, so that ``d < -V(1/2)`` makes f negative at the upper bound."""
    # --- arrange ----------------------
    volterra = FormulaRegistry.formula_from_number((2, 16, 11)).bind_xc_fun((0.0,))

    # --- act --------------------------
    value_at_one_half = volterra(0.5, 0.0)
    values = [volterra(0.00025 * i, 0.0) for i in range(2001)]

    # --- assert -----------------------
    assert value_at_one_half < 0.0
    assert min(values) == value_at_one_half


def test_volterra_function_steps_beyond_20_change_f_by_less_than_2_to_the_minus_80():
    """In the removed intervals of steps 21 to 26, Volterra's function after 20 steps is exactly 0, while after 26
    steps, computed by mpmath, it lies within 2^-80 of 0, so f after 26 steps has the sign of f after 20 steps at every
    level of the recipes, the smallest of which is 2^-60."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 16, 11))
    volterra = formula.bind_xc_fun((0.0,))
    smallest_level = min(candidate.id.param_values[0] for candidate in formula.build_all_candidates())
    x_values = _x_values_in(
        _removed_intervals_toward_0_and_three_eighths(N_VOLTERRA_STEPS + 1, N_VOLTERRA_REFERENCE_STEPS)
    )

    # --- act / assert -----------------
    assert smallest_level == 2.0**-60
    with mpmath.workdps(MPMATH_DIGITS):
        for x in x_values:
            reference_value, _ = _volterra_function_by_mpmath(x, N_VOLTERRA_REFERENCE_STEPS)
            assert volterra(x, 0.0) == 0.0, x
            assert 0 < abs(reference_value) < mpmath.mpf(2) ** -80, x
            assert smallest_level + reference_value > 0, x
