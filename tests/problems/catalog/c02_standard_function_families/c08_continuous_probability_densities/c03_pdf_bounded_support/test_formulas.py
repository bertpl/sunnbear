"""Every density formula with bounded support keeps full precision next to its root ``x = r + c``, agrees with mpmath,
and stays finite at and past the ends of its support."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.utils.math_functions.distributions.mpmath_log_densities import MPMATH_LOG_DENSITIES

# _DISTRIBUTIONS maps each formula number to the prefix of its distribution in `MPMATH_LOG_DENSITIES`, and to its
# support's upper end at its shape parameters, or None for a periodic density, which c only shifts.
_DISTRIBUTIONS = {
    (2, 8, 3, 1): ("beta", lambda alpha, beta: 1.0),
    (2, 8, 3, 2): ("von_mises", None),
    (2, 8, 3, 3): ("logit_normal", lambda mu, sigma: 1.0),
    (2, 8, 3, 4): ("irwin_hall", lambda n: n),
    (2, 8, 3, 5): ("wrapped_cauchy", None),
}


def _position(x: float, c: float, r: float, upper_end: float | None):
    """Return ``y`` in mpmath: ``x`` stretched about 0 for ``c > 0`` and about the upper end for ``c < 0``, or shifted
    for a periodic density."""
    x, c, r = mpmath.mpf(x), mpmath.mpf(c), mpmath.mpf(r)
    if upper_end is None or c == 0:
        return x - c
    elif c > 0:
        return x * r / (r + c)
    else:
        e = mpmath.mpf(upper_end)
        return e - (e - x) * (e - r) / (e - r - c)


def test_the_distributions_name_every_formula_with_bounded_support():
    """`_DISTRIBUTIONS` names exactly the formulas of the category "PDF - bounded support"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 8, 3)
    }

    # --- assert -----------------------
    assert set(_DISTRIBUTIONS) == formula_numbers_in_category


@pytest.mark.parametrize("formula_number", _DISTRIBUTIONS)
@pytest.mark.parametrize("c", [0.05, -0.07])
def test_formula_changes_sign_beside_its_root(formula_number, c):
    """Every candidate's function is nonzero and has opposite signs 2 floats below and 2 floats above the float nearest
    its root ``r + c``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r = candidate.id.param_values[-3]
        x_root = r + c
        below = candidate.xc_fun(math.nextafter(math.nextafter(x_root, -math.inf), -math.inf), c)
        above = candidate.xc_fun(math.nextafter(math.nextafter(x_root, math.inf), math.inf), c)
        assert below < 0.0 < above or above < 0.0 < below, candidate.id


@pytest.mark.parametrize("formula_number", _DISTRIBUTIONS)
@pytest.mark.parametrize("c_fraction", [0.0, 0.3, -0.3])
def test_formula_agrees_with_mpmath(formula_number, c_fraction):
    """At the first, middle and last valid tuple of each recipe, the formula is within 1e-12 of mpmath's
    ``p(y) - p(r)``, relatively, at x-values next to the root and across the interval, for ``c`` that shifts and that
    stretches."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    distribution, upper_end_of = _DISTRIBUTIONS[formula_number]
    log_density = MPMATH_LOG_DENSITIES[distribution]

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.check_param_tuple_validity(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            candidate = formula.build_candidate(param_values)
            *shape_values, r, _, _ = param_values
            upper_end = upper_end_of(*shape_values) if upper_end_of is not None else None
            a, b = formula.interval_bounds(*param_values)
            c = c_fraction * min(r, (upper_end - r) if upper_end is not None else r)
            x_root = r + c
            x_values = [0.5 * (a + c + x_root), x_root * (1.0 - 1e-9), x_root * (1.0 + 1e-12), 0.5 * (x_root + b + c)]
            for x in x_values:
                with mpmath.workdps(60):
                    y = _position(x, c, r, upper_end)
                    if upper_end is not None and not 0 < y < upper_end:
                        continue
                    expected = float(
                        mpmath.exp(log_density(y, *shape_values))
                        - mpmath.exp(log_density(mpmath.mpf(r), *shape_values))
                    )
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=1e-300), (candidate.id, x, c)


@pytest.mark.parametrize("formula_number", _DISTRIBUTIONS)
def test_formula_is_finite_everywhere_around_its_interval(formula_number):
    """At the first, middle and last candidate, ``f`` is finite and does not raise at the support's ends, past them
    and far from the interval, for ``c`` that shifts and that stretches."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidates = formula.build_all_candidates()

    # --- act / assert -----------------
    for candidate in (candidates[0], candidates[len(candidates) // 2], candidates[-1]):
        a, b = candidate.a, candidate.b
        for c in (-0.5 * (b - a), 0.0, 0.5 * (b - a)):
            for x in (0.0, c, a, b, 1.0, a - 1.0, b + 1.0, 1e3 * (b + 1.0), -1e300, 1e300):
                assert math.isfinite(candidate.xc_fun(x, c)), (candidate.id, x, c)
