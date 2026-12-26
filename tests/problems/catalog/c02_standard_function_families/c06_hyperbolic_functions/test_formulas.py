"""`HyperbolicCosine`, `HyperbolicTangent` and `HyperbolicCotangent` keep full precision next to the root, where
subtracting 2 nearly equal values would cancel their leading digits.
"""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position

# mpmath computes the reference values with this many decimal digits.
MPMATH_DIGITS = 50


def test_hyperbolic_cosine_has_the_sign_of_x_minus_its_root_next_to_its_root():
    """At ``c = 0``, `HyperbolicCosine` is 0 at its root ``x = b/2`` and nonzero at the floats next to it, also where
    ``cosh(x)`` and ``cosh(b/2)`` round to the same float."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 6, 2))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = 0.5 * candidate.b
        assert candidate.xc_fun(root, 0.0) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, -math.inf), 0.0) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, math.inf), 0.0) > 0.0, candidate.id


@pytest.mark.parametrize("c", [0.0, 0.3, -0.7])
def test_hyperbolic_tangent_at_d_equal_to_1_has_the_sign_of_x_minus_c_next_to_its_root(c):
    """At ``d = 1``, `HyperbolicTangent` is 0 at its root ``x = c`` and has the sign of ``x - c`` at the floats next
    to it, where ``1 + tanh(x - c)`` rounds to 1."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 6, 3))
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[1] == 1.0]

    # --- act / assert -----------------
    assert len(candidates) == 161  # the sweep of b, which holds the subset's tuples at d = 1 too
    for candidate in candidates:
        assert candidate.xc_fun(c, c) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(c, -math.inf), c) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(c, math.inf), c) > 0.0, candidate.id


def test_hyperbolic_tangent_keeps_full_precision_at_every_d():
    """At every ``d`` of the candidates of `HyperbolicTangent`, the formula agrees with ``1 + tanh(x) - d`` from
    mpmath at x-values around the root, to within a few ulps of the larger of ``1 + tanh(x)`` and ``d``.

    Computed by adding 1 to ``tanh(x)``, ``1 + tanh(x)`` has an error of about 1e-16 whatever its size, which next to
    a root at ``d = 10^-15`` is about 10 % of ``d``.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 6, 3))
    # 1 candidate per level: at c = 0 the function does not depend on b
    candidates = list(
        {candidate.id.param_values[1]: candidate for candidate in formula.build_all_candidates()}.values()
    )

    # --- act / assert -----------------
    assert len(candidates) == 151  # the levels of the subset, from 10^-15 to 1
    with mpmath.workdps(MPMATH_DIGITS):
        for candidate in candidates:
            [_, d] = candidate.id.param_values
            root = math.atanh(d - 1.0)
            for x in (root - 1.0, root - 1e-6, root, root + 1e-6, root + 1.0):
                one_plus_tanh = 1 + mpmath.tanh(mpmath.mpf(x))
                expected = float(one_plus_tanh - d)
                max_error = 8 * math.ulp(max(float(one_plus_tanh), d))
                assert abs(candidate.xc_fun(x, 0.0) - expected) <= max_error, (candidate.id, x)


@pytest.mark.parametrize("c", [0.0, 2.0**-22, -(2.0**-22)])
def test_hyperbolic_cotangent_agrees_with_mpmath(c):
    """At each recipe's first, middle and last tuple, `HyperbolicCotangent` is within 1e-12 of mpmath, relatively, at
    x-values from the bounds to a relative distance of ``10^-9`` from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 6, 4))

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        r, a, b = candidate.id.param_values
        root = r + c
        for x in (a, 0.5 * (a + root), root * (1.0 - 1e-9), root * (1.0 + 1e-9), 2.0 * root, b):
            with mpmath.workdps(200):  # at the largest r, 128, coth(r) differs from 1 by only about 10^-111
                y = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
                expected = float(mpmath.coth(y) - mpmath.coth(mpmath.mpf(r)))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x)


def test_hyperbolic_cotangent_has_opposite_signs_at_the_floats_next_to_its_root():
    """At ``c = 0``, every candidate of `HyperbolicCotangent` is 0 at its root ``x = r``, positive at the float below it
    and negative at the float above it, also where ``coth(r)`` rounds to 1."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 6, 4))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r, _, _ = candidate.id.param_values
        assert candidate.xc_fun(r, 0.0) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(r, -math.inf), 0.0) > 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(r, math.inf), 0.0) < 0.0, candidate.id
