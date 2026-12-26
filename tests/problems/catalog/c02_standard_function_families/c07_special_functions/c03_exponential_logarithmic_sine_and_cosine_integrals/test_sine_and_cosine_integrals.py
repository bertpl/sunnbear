"""The formulas of the sine integral Si and the cosine integral Ci agree with mpmath, and change sign at their roots."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

_SINE_INTEGRAL_NUMBER = (2, 7, 3, 3)
_COSINE_INTEGRAL_NUMBER = (2, 7, 3, 4)
# The smallest `xtol` of a benchmark solve is about 2^-39 of the interval's width; the test evaluates the formula closer
# to the root than that, at this power of 2 of the interval's width.
_LOG2_DISTANCE_FROM_ROOT = -44


def _mpmath_sine_integral_formula(x: float, c: float, n: float, d: float) -> mpmath.mpf:
    """Return ``Si(x - c) - (pi/2 + d)``."""
    return mpmath.si(mpmath.mpf(x) - mpmath.mpf(c)) - mpmath.pi / 2 - mpmath.mpf(d)


def _mpmath_cosine_integral_formula(x: float, c: float, n: float, a: float) -> mpmath.mpf:
    """Return ``Ci(x*exp(-c/n))``."""
    return mpmath.ci(mpmath.mpf(x) * mpmath.exp(-mpmath.mpf(c) / n))


@pytest.mark.parametrize(
    "formula_number, mpmath_formula",
    [
        pytest.param(_SINE_INTEGRAL_NUMBER, _mpmath_sine_integral_formula, id="sine_integral"),
        pytest.param(_COSINE_INTEGRAL_NUMBER, _mpmath_cosine_integral_formula, id="cosine_integral"),
    ],
)
@pytest.mark.parametrize("c", [0.0, 0.1, -0.1])
def test_formula_agrees_with_mpmath(formula_number, mpmath_formula, c):
    """At each recipe's first, middle and last tuple, the formula agrees with mpmath to a relative error of 1e-14, plus
    the effect of a relative error of 1e-15 in the shifted or scaled x.

    That effect is at most 1e-15, because the slopes of ``Si`` and ``Ci`` are at most ``1/x``.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        for share in (0.0, 0.001, 0.1, 0.5, 0.9, 1.0):
            x = candidate.a + share * (candidate.b - candidate.a)
            with mpmath.workdps(60):
                expected = mpmath_formula(x, c, *candidate.id.param_values)
                error = abs(mpmath.mpf(candidate.xc_fun(x, c)) - expected)
                assert error <= 1e-15 + 1e-14 * abs(expected), (candidate.id, x)


@pytest.mark.parametrize(
    "formula_number, x_first_crest", [(_SINE_INTEGRAL_NUMBER, math.pi), (_COSINE_INTEGRAL_NUMBER, 0.5 * math.pi)]
)
def test_every_wave_of_the_interval_crosses_the_level(formula_number, x_first_crest):
    """At ``c = 0``, a candidate is positive at its crests and negative at its troughs, so its interval holds
    ``2*n - 1`` roots.

    The candidates of ``Si`` with a level below its limit ``pi/2`` are left out, because they have fewer roots.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        n = candidate.id.param_values[0]
        if formula_number == _SINE_INTEGRAL_NUMBER and candidate.id.param_values[1] < 0.0:
            continue
        # n can be very large, so the test checks only the first 2, the middle and the last 2 extrema
        for i_extremum in {0.0, min(1.0, 2.0 * n - 2.0), n - 1.0, max(2.0 * n - 3.0, 0.0), 2.0 * n - 2.0}:
            # the crests have an even index, and the troughs an odd one
            sign = 1.0 - 2.0 * (i_extremum % 2.0)
            assert sign * candidate.xc_fun(x_first_crest + i_extremum * math.pi, 0.0) > 0.0, (candidate.id, i_extremum)


def _compute_first_root_of_sine_integral_formula(c: float, n: float, d: float) -> float:
    """Return the root of ``Si(x - c) - (pi/2 + d)`` on the first rise of ``Si``, between 0 and its first crest."""
    with mpmath.workdps(30):
        root_at_c_0 = mpmath.findroot(
            lambda x: _mpmath_sine_integral_formula(x, 0.0, n, d), (0.0, mpmath.pi), solver="anderson"
        )
        return float(root_at_c_0 + c)


def _compute_first_root_of_cosine_integral_formula(c: float, n: float, a: float) -> float:
    """Return the first root of ``Ci(x*exp(-c/n))``."""
    with mpmath.workdps(30):
        return float(mpmath.findroot(mpmath.ci, 0.6165) * mpmath.exp(mpmath.mpf(c) / n))


@pytest.mark.parametrize(
    "formula_number, compute_first_root",
    [
        pytest.param(_SINE_INTEGRAL_NUMBER, _compute_first_root_of_sine_integral_formula, id="sine_integral"),
        pytest.param(_COSINE_INTEGRAL_NUMBER, _compute_first_root_of_cosine_integral_formula, id="cosine_integral"),
    ],
)
@pytest.mark.parametrize("c", [0.0, 0.1, -0.05])
def test_formula_changes_sign_next_to_its_first_root(formula_number, compute_first_root, c):
    """Every candidate is negative just left of its first root and positive just right of it, at a distance of
    2^`_LOG2_DISTANCE_FROM_ROOT` times the interval's width."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = compute_first_root(c, *candidate.id.param_values)
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        assert candidate.xc_fun(root - distance, c) < 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) > 0.0, candidate.id
