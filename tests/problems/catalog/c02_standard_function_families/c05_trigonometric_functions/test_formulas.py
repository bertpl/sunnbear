"""These tests cover what the trigonometric function formulas add to the plain functions:

- the precision of `Cosine`, `Secant` and `InverseTangent` next to the root, where subtracting 2 nearly equal values
  would cancel their leading digits;
- the sign changes of `TangentAcrossPoles` and `Secant`, and their finite values at or next to their poles;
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
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position

# mpmath computes the reference values with this many decimal digits.
MPMATH_DIGITS = 50


def test_cosine_keeps_full_precision_next_to_its_root():
    """At ``c = 0`` and every ``d``, `Cosine` agrees with ``cos(pi*x/2) - cos(pi*d/2)`` from mpmath next to its root
    ``x = d``, to within a relative 1e-8.

    The tolerance covers the rounding of ``pi*x/2``, which at a relative distance of 1e-6 from the root changes
    ``pi*x/2 - pi*d/2`` by up to about 1e-10 of its value.

    Computed as the difference of 2 cosines, the function would have an error of about 1e-16, which for a small ``d`` is
    many orders of magnitude larger than the function's value at a relative distance of 1e-6 from the root.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 2))

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for candidate in formula.build_all_candidates():
            [d] = candidate.id.param_values
            for x in (0.5 * d, d * (1.0 - 1e-6), d * (1.0 + 1e-6), 1.5 * d):
                half_pi = mpmath.pi / 2
                expected = float(mpmath.cos(half_pi * mpmath.mpf(x)) - mpmath.cos(half_pi * mpmath.mpf(d)))
                assert candidate.xc_fun(x, 0.0) == pytest.approx(expected, rel=1e-8, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("c", [0.0, 0.3, -0.7])
def test_inverse_tangent_at_d_equal_to_1_has_the_sign_of_x_minus_c_next_to_its_root(c):
    """At ``d = 1``, `InverseTangent` is 0 at its root ``x = c`` and has the sign of ``x - c`` at the floats next to
    the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 7))
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[1] == 1.0]

    # --- act / assert -----------------
    assert len(candidates) == 241  # the sweep of b, which holds the subset's tuples at d = 1 too
    for candidate in candidates:
        assert candidate.xc_fun(c, c) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(c, -math.inf), c) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(c, math.inf), c) > 0.0, candidate.id


def test_inverse_tangent_keeps_full_precision_at_every_d():
    """At every ``d`` of the candidates of `InverseTangent`, the formula agrees with ``(2/pi)*atan(x) + 1 - d``
    from mpmath at x-values around the root, to within a few ulps of the larger of ``(2/pi)*atan(x) + 1`` and ``d``.

    If it were computed by adding 1 to ``(2/pi)*atan(x)``, ``(2/pi)*atan(x) + 1`` would have an error of about 1e-16
    whatever its size, which next to a root at ``d = 2^-30`` is about 1e-7 of ``d``.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 7))
    # 1 candidate per level: at c = 0 the function does not depend on b
    candidates = list(
        {candidate.id.param_values[1]: candidate for candidate in formula.build_all_candidates()}.values()
    )

    # --- act / assert -----------------
    assert len(candidates) == 121  # the levels of the subset, from 2^-30 to 1
    with mpmath.workdps(MPMATH_DIGITS):
        for candidate in candidates:
            [_, d] = candidate.id.param_values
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


@pytest.mark.parametrize(
    "formula_number, x_values_fun",
    [
        pytest.param((2, 5, 4), _x_values_between_roots_and_poles_of_tangent, id="tangent_across_poles"),
        pytest.param((2, 5, 5), _x_values_between_roots_and_poles_of_secant, id="secant"),
    ],
)
def test_formula_changes_sign_2_n_plus_1_times(formula_number, x_values_fun):
    """At ``c = 0``, a formula with poles changes sign ``2*n + 1`` times on its interval: at its roots and at its poles.

    The test covers the candidates with ``n`` up to 64, which keeps it fast.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[0] <= 64]

    # --- act / assert -----------------
    for candidate in candidates:
        n = candidate.id.param_values[0]
        signs = [math.copysign(1.0, candidate.xc_fun(x, 0.0)) for x in x_values_fun(candidate)]
        n_sign_changes = sum(1 for sign_before, sign_after in itertools.pairwise(signs) if sign_before != sign_after)
        assert n_sign_changes == 2 * n + 1, candidate.id


def test_tangent_across_poles_is_finite_at_its_poles():
    """At ``c = 0``, `TangentAcrossPoles` is finite at the odd integers, where its poles lie, and at least about as
    large there as the rounding of ``0.5*pi*x`` allows.

    The function does not depend on ``n``, so the candidate with the widest interval covers the poles of all others.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 4))
    candidate = max(formula.build_all_candidates(), key=lambda candidate: candidate.b)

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
        assert 0.99 / math.ulp(0.5 * math.pi * k) < abs(value) < math.inf, k


def test_secant_has_opposite_signs_at_the_floats_next_to_its_root():
    """At ``c = 0``, every candidate of `Secant` is 0 at the root next to the upper bound, negative at the float below
    it and positive at the float above it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 5))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        _, d, _ = candidate.id.param_values
        root = smallest_positive_root_of_secant_minus_level(d)
        assert candidate.xc_fun(root, 0.0) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, -math.inf), 0.0) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, math.inf), 0.0) > 0.0, candidate.id


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
def test_secant_agrees_with_mpmath(c):
    """At each recipe's first, middle and last tuple, `Secant` agrees with ``sec(u) - sec(r)`` from mpmath at x-values
    from the bottom of the valley around ``x = 0`` to the upper bound, including 2 at a relative distance of ``10^-9``
    from the root.

    ``r`` is the root as the formula rounds it. For a large ``d``, that rounding changes the level ``1 + d`` by up to
    about ``10^-8`` of its value, so ``1 + d`` itself would be a less precise reference.

    The tolerance is a relative 1e-12, plus the effect of the formula's pole at the float ``0.5*pi``, which lies 6e-17
    from ``pi/2``: that effect grows as ``u`` or ``r`` comes closer to the pole.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 5))

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        half_pi = mpmath.pi / 2
        for candidate in first_middle_and_last_candidate_per_recipe(formula):
            r = mpmath.mpf(smallest_positive_root_of_secant_minus_level(candidate.id.param_values[1]))
            root = float(r + c)
            for x in (
                0.0,
                0.5 * root,
                root * (1.0 - 1e-9),
                root * (1.0 + 1e-9),
                0.5 * (root + candidate.b),
                candidate.b,
            ):
                # the helper stretches about 0 for a positive c, and the secant about its pole at pi/2 for a negative
                # c, so the helper gets the distance pi/2 - x to the pole, and -c
                u = half_pi - mpmath_shifted_or_stretched_position(half_pi - x, -c, half_pi - r, math.inf)
                expected = float(mpmath.sec(u) - mpmath.sec(r))
                rtol = 1e-12 + 2e-16 / float(half_pi - max(u, r))
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=rtol, abs=0.0), (candidate.id, x)


def test_secant_agrees_with_mpmath_far_from_its_upper_bound():
    """At ``c = 0`` and each recipe's first, middle and last tuple with a pole in the interval, `Secant` agrees with
    ``sec(x) - sec(r)`` from mpmath at x-values near the lower bound.

    The allowed error is about the effect of a change of x by a few floats, because the formula rounds ``x - r`` and
    ``pi/2 - x``.

    The allowed error also grows with the size of f, because the formula computes f as a product with the factor
    ``sin((x - r)/2)``, so the rounding error of ``x - r`` is multiplied by the other factors.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 5))
    candidates = [
        candidate
        for candidate in first_middle_and_last_candidate_per_recipe(formula)
        if candidate.id.param_values[0] >= 1.0
    ]

    # --- act / assert -----------------
    assert len(candidates) == 9  # the 3 tuples of each recipe with poles
    with mpmath.workdps(MPMATH_DIGITS):
        for candidate in candidates:
            r = mpmath.mpf(smallest_positive_root_of_secant_minus_level(candidate.id.param_values[1]))
            for x in (candidate.a, candidate.a + 0.7, candidate.a + 1.4, candidate.a + 2.5):
                expected = float(mpmath.sec(x) - mpmath.sec(r))
                slope = abs(float(mpmath.sec(x) * mpmath.tan(x)))
                max_error = 4.0 * math.ulp(x) * max(1.0, slope, abs(expected)) + 1e-12 * abs(expected)
                assert abs(candidate.xc_fun(x, 0.0) - expected) <= max_error, (candidate.id, x)


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
def test_secant_is_finite_and_changes_sign_next_to_its_poles(c):
    """At each recipe's first, middle and last tuple, `Secant` is finite at the 9 floats around the 1st, the 2nd and the
    last pole of the interval, counted from the upper bound, and has opposite signs on the 2 sides of each."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 5))

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        n, d, _ = candidate.id.param_values
        for i in {i for i in (1, 2, int(n)) if 1 <= i <= n}:
            if c >= 0.0:
                pole = 0.5 * math.pi - i * math.pi + c
            else:
                distance_from_root_to_pole = 0.5 * math.pi - smallest_positive_root_of_secant_minus_level(d)
                pole = 0.5 * math.pi - i * math.pi * (1.0 - c / distance_from_root_to_pole)
            values = [candidate.xc_fun(pole + k * math.ulp(pole), c) for k in range(-4, 5)]
            assert all(math.isfinite(value) for value in values), (candidate.id, i)
            # right of every pole with an odd i lies a valley, in which f goes to infinity next to the pole
            sign_right_of_pole = 1.0 if i % 2 == 1 else -1.0
            assert sign_right_of_pole * values[0] < 0.0 < sign_right_of_pole * values[-1], (candidate.id, i)


def test_secant_is_nan_for_a_c_that_moves_its_root_or_a_pole_across_a_bound():
    """At each recipe's first, middle and last tuple, `Secant` is NaN on the whole interval just beyond 2 limits of
    ``c``, and finite just inside them.

    At the upper limit, the root next to the upper bound reaches that bound. At the lower limit, which exists only with
    a pole in the interval, the leftmost pole reaches the lower bound.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 5, 5))

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        n, d, d2 = candidate.id.param_values
        distance_from_root_to_pole = 0.5 * math.pi - smallest_positive_root_of_secant_minus_level(d)
        c_limits = [distance_from_root_to_pole - d2]
        if n >= 1.0:
            c_limits.append(-distance_from_root_to_pole / (2.0 * n))
        for c_limit in c_limits:
            for x in (candidate.a, 0.0, candidate.b):
                assert math.isfinite(candidate.xc_fun(x, c_limit * (1.0 - 1e-6))), (candidate.id, c_limit, x)
                assert math.isnan(candidate.xc_fun(x, c_limit * (1.0 + 1e-6))), (candidate.id, c_limit, x)
