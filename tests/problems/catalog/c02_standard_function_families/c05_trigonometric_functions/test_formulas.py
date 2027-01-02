"""These tests cover what the trigonometric function formulas add to the plain functions:

- the precision of `InverseTangent` next to the root, where subtracting 2 nearly equal values would cancel their leading
  digits;
- the agreement of `Secant` with mpmath far from its upper bound;
- the sign changes of `TangentAcrossPoles` and `Secant`, and the size of the tangent at its poles;
- the values of ``c`` for which `Secant` is NaN.
"""

import itertools
import math

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c05_trigonometric_functions.f05_secant import (
    smallest_positive_root_of_secant_minus_level,
)
from sunnbear._core.problems.core import CandidateTestProblem, FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

from .finite_values_specs import poles_of_secant_with_index_and_c

# mpmath computes the reference values with this many decimal digits.
MPMATH_DIGITS = 50


def test_inverse_tangent_keeps_full_precision_at_every_d():
    """From ``d = 2^-30`` to ``d = 1``, `InverseTangent` agrees with ``(2/pi)*atan(x) + 1 - d`` from mpmath at x-values
    around the root, to within a few ulps of the larger of ``(2/pi)*atan(x) + 1`` and ``d``.

    If it were computed by adding 1 to ``(2/pi)*atan(x)``, ``(2/pi)*atan(x) + 1`` would have an error of about 1e-16
    whatever its size, which next to a root at ``d = 2^-30`` is about 1e-7 of ``d``.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 7))
    # the formula computes f with a different expression up to `MAX_D_FOR_TAIL_EVALUATION` than above it, so the values
    # cover both
    d_values = (2.0**-30, 2.0**-25, 2.0**-20, 2.0**-15, 2.0**-10, 0.01, 0.1, 0.3, 0.5, 0.51, 0.7, 0.9, 1.0)

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for d in d_values:
            # at c = 0 the function does not depend on b, as long as the root lies inside the interval
            candidate = formula.build_candidate((2.0**50, d))
            root = math.tan(0.5 * math.pi * (d - 1.0))
            for x in (root - 1.0, root * (1.0 - 1e-6), root, root * (1.0 + 1e-6), root + 1.0):
                one_plus_scaled_atan = 1 + 2 * mpmath.atan(mpmath.mpf(x)) / mpmath.pi
                expected = float(one_plus_scaled_atan - d)
                max_error = 8 * math.ulp(max(float(one_plus_scaled_atan), d))
                assert abs(candidate.xc_fun(x, 0.0) - expected) <= max_error, (candidate.id, x)


def _x_values_between_roots_and_poles_of_tangent(candidate: CandidateTestProblem) -> list[float]:
    """Return the bounds of a `TangentAcrossPoles` candidate and x-values 0.1 apart, none on an integer.

    The roots and the poles lie at integers, so each of them lies between 2 of the x-values.
    """
    n_x_values = round(10 * (candidate.b - candidate.a))
    return [candidate.a, *(candidate.a + 0.1 * (i + 0.5) for i in range(n_x_values)), candidate.b]


def _x_values_between_roots_and_poles_of_secant(candidate: CandidateTestProblem) -> list[float]:
    """Return the bounds of a `Secant` candidate and 1 x-value between every 2 neighboring roots or poles."""
    n, d, _ = candidate.id.param_values
    # These are the bottom of each valley and the top of each upside-down valley.
    x_values = [-k * math.pi for k in range(int(n) + 1)]
    # These x-values lie halfway between each root and the pole next to it, on both sides of a valley.
    halfway = 0.5 * (smallest_positive_root_of_secant_minus_level(d) + 0.5 * math.pi)
    x_values += [-k * math.pi + offset for k in range(0, int(n) + 1, 2) for offset in (-halfway, halfway)]
    return [*sorted(x for x in x_values if candidate.a <= x < candidate.b), candidate.b]


# The parameter values have a small ``n``, which keeps the test fast.
@pytest.mark.parametrize(
    "formula_number, param_tuples, x_values_fun",
    [
        pytest.param(
            (2, 5, 4),
            [(1.0,), (2.0,), (9.0,), (64.0,)],
            _x_values_between_roots_and_poles_of_tangent,
            id="tangent_across_poles",
        ),
        pytest.param(
            (2, 5, 5),
            [(0.0, 2.0**-40, 1.0), (1.0, 2.0**-20, 2.0**-30), (33.0, 2.0**-20, 2.0**-20), (64.0, 2.0**5.5, 2.0**-9)],
            _x_values_between_roots_and_poles_of_secant,
            id="secant",
        ),
    ],
)
def test_formula_changes_sign_2_n_plus_1_times(formula_number, param_tuples, x_values_fun):
    """At ``c = 0``, a formula with poles changes sign ``2*n + 1`` times on its interval: at its roots and at its
    poles."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in map(formula.build_candidate, param_tuples):
        n = candidate.id.param_values[0]
        signs = [math.copysign(1.0, candidate.xc_fun(x, 0.0)) for x in x_values_fun(candidate)]
        n_sign_changes = sum(1 for sign_before, sign_after in itertools.pairwise(signs) if sign_before != sign_after)
        assert n_sign_changes == 2 * n + 1, candidate.id


def test_tangent_across_poles_is_large_at_its_poles():
    """At ``c = 0``, `TangentAcrossPoles` is large at the odd integers, where its poles lie: its absolute value exceeds
    0.99 divided by 1 ulp of ``0.5*pi*x``.

    The function does not depend on ``n``, so the candidate with the widest interval covers the poles of all others.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 4))
    candidate = max(load_fixed_test_problems(formula), key=lambda candidate: candidate.b)

    # --- act --------------------------
    [n] = candidate.id.param_values
    positive_odd_integers = [*range(1, 2**20, 2)]
    positive_odd_integers += [2 * round(0.5 * n * 2.0 ** (-0.01 * i)) - 1 for i in range(1000)]
    odd_integers = [side * k for k in positive_odd_integers for side in (-1, 1)]
    values = [candidate.xc_fun(float(k), 0.0) for k in odd_integers]

    # --- assert -----------------------
    assert n == 2.0**30
    for k, value in zip(odd_integers, values, strict=True):
        # 0.5*pi*k is rounded by at most 1 ulp in all, and next to a pole, the tangent is 1 over the distance to it
        assert 0.99 / math.ulp(0.5 * math.pi * k) < abs(value), k


def test_secant_agrees_with_mpmath_far_from_its_upper_bound():
    """At ``c = 0`` and with at least 1 pole in the interval, `Secant` agrees with ``sec(x) - sec(r)`` from mpmath at
    x-values near the lower bound, which include the bottom of a valley.

    The allowed error is about the effect of a change of x by a few floats, because the formula rounds ``pi/2 - x``.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 5))
    param_tuples = [
        (1.0, 2.0**-20, 2.0**-30),
        (33.0, 2.0**-20, 2.0**-20),
        (64.0, 2.0**5.5, 2.0**-9),
        (1449.0, 2.0**-15, 2.0**-16),
        (46341.0, 2.0**-18.5, 2.0**-15),
        (1048576.0, 0.25, 0.25),
        (1048577.0, 2.0**-20, 2.0**-20),
    ]

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for candidate in map(formula.build_candidate, param_tuples):
            r = mpmath.mpf(smallest_positive_root_of_secant_minus_level(candidate.id.param_values[1]))
            for x in (candidate.a, *(candidate.a + offset for offset in (0.7, 1.4, 2.5, math.pi))):
                expected = float(mpmath.sec(x) - mpmath.sec(r))
                slope = abs(float(mpmath.sec(x) * mpmath.tan(x)))
                max_error = 4.0 * math.ulp(x) * slope + 1e-12 * abs(expected)
                assert abs(candidate.xc_fun(x, 0.0) - expected) <= max_error, (candidate.id, x)


def test_secant_changes_sign_across_its_poles():
    """At each fixed test problem with a pole, `Secant` has opposite signs 4 ulps left and right of the poles that
    `poles_of_secant_with_index_and_c` gives."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 5))
    candidates = [candidate for candidate in load_fixed_test_problems(formula) if candidate.id.param_values[0] >= 1.0]

    # --- act / assert -----------------
    assert candidates
    for candidate in candidates:
        for i, c, pole in poles_of_secant_with_index_and_c(candidate):
            value_left, value_right = (candidate.xc_fun(pole + k * math.ulp(pole), c) for k in (-4, 4))
            # right of every pole with an odd i lies a valley, in which f goes to infinity next to the pole
            sign_right_of_pole = 1.0 if i % 2 == 1 else -1.0
            assert sign_right_of_pole * value_left < 0.0 < sign_right_of_pole * value_right, (candidate.id, i, c)


def test_secant_is_nan_for_a_c_that_moves_its_root_or_a_pole_across_a_bound():
    """At each fixed test problem, `Secant` is NaN on the whole interval just beyond 2 limits of ``c``, and finite just
    inside them.

    At the upper limit, the root next to the upper bound reaches that bound. At the lower limit, which exists only with
    a pole in the interval, the leftmost pole reaches the lower bound.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 5))

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        n, d, d2 = candidate.id.param_values
        distance_from_root_to_pole = 0.5 * math.pi - smallest_positive_root_of_secant_minus_level(d)
        c_limits = [distance_from_root_to_pole - d2]
        if n >= 1.0:
            c_limits.append(-distance_from_root_to_pole / (2.0 * n))
        for c_limit in c_limits:
            for x in (candidate.a, 0.0, candidate.b):
                assert math.isfinite(candidate.xc_fun(x, c_limit * (1.0 - 1e-6))), (candidate.id, c_limit, x)
                assert math.isnan(candidate.xc_fun(x, c_limit * (1.0 + 1e-6))), (candidate.id, c_limit, x)
