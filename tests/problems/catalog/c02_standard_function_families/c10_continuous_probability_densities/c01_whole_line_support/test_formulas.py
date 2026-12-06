"""Every density formula with whole-line support keeps full precision next to its root ``x = r + c``, and agrees with
mpmath."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry


def _log_emg_density(y, lambda_):
    """Return the logarithm of the exponentially modified Gaussian density without its factor ``lambda``, in mpmath."""
    return lambda_ * lambda_ / 2 - lambda_ * y + mpmath.log(mpmath.ncdf(y - lambda_))


# _LOG_DENSITIES maps each formula number to the logarithm of its density in mpmath, at its shape parameter, if any.
_LOG_DENSITIES = {
    (2, 10, 1, 1): lambda y, shape: -y * y / 2,
    (2, 10, 1, 2): lambda y, nu: -(nu + 1) / 2 * mpmath.log(1 + y * y / nu),
    (2, 10, 1, 3): lambda y, shape: -mpmath.log(1 + y * y),
    (2, 10, 1, 4): lambda y, shape: -y - 2 * mpmath.log(1 + mpmath.exp(-y)),
    (2, 10, 1, 5): lambda y, shape: -abs(y),
    (2, 10, 1, 6): lambda y, shape: -y - mpmath.exp(-y),
    (2, 10, 1, 7): lambda y, beta: -(abs(y) ** beta),
    (2, 10, 1, 8): lambda y, alpha: -y * y / 2 + mpmath.log(mpmath.ncdf(alpha * y)),
    (2, 10, 1, 9): _log_emg_density,
}


def test_the_log_densities_name_every_formula_with_whole_line_support():
    """`_LOG_DENSITIES` names exactly the formulas of category 2.10.1."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 10, 1)
    }

    # --- assert -----------------------
    assert set(_LOG_DENSITIES) == formula_numbers_in_category


@pytest.mark.parametrize("formula_number", _LOG_DENSITIES)
@pytest.mark.parametrize("c", [0.05, -0.07])
def test_formula_changes_sign_beside_its_root(formula_number, c):
    """Every candidate is nonzero, with opposite signs, 2 floats either side of the float nearest its root ``r + c``.

    Subtracting the 2 values of the density would make the function exactly 0 on an interval of x around the root, as
    wide as about the spacing of the floats near ``r`` times ``r``'s distance from the mode.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r = candidate.id.param_values[-3]
        x_root = r + c
        below = candidate.xc_fun(math.nextafter(math.nextafter(x_root, -math.inf), -math.inf), c)
        above = candidate.xc_fun(math.nextafter(math.nextafter(x_root, math.inf), math.inf), c)
        assert below < 0.0 < above or above < 0.0 < below, candidate.id


@pytest.mark.parametrize("formula_number", _LOG_DENSITIES)
def test_formula_agrees_with_mpmath(formula_number):
    """At the first, middle and last valid tuple of each recipe, the formula is within 1e-12 of mpmath's
    ``p(x - c) - p(r)``, relatively, at x-values next to the root, at the mode where the interval holds it, and across
    the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    log_density = _LOG_DENSITIES[formula_number]
    c = 0.0

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.is_param_tuple_valid(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            candidate = formula.build_candidate(param_values)
            *shape_values, r, _, _ = param_values
            a, b = formula.interval_bounds(*param_values)
            shape = shape_values[0] if shape_values else None
            x_values = [a, 0.5 * (a + r), r * (1.0 - 1e-9), r * (1.0 + 1e-12), 0.5 * (r + b), b]
            if a < 0.0 < b:
                x_values.append(0.0)
            for x in x_values:
                with mpmath.workdps(60):
                    log_level = log_density(mpmath.mpf(r), shape)
                    # exp(L_r)*expm1(L_y - L_r), so that 60 digits suffice where the level is close to 1
                    log_ratio = log_density(mpmath.mpf(x) - c, shape) - log_level
                    expected = float(mpmath.exp(log_level) * mpmath.expm1(log_ratio))
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=1e-300), (candidate.id, x)
