"""The formulas of the quantile functions agree with mpmath, keep their precision next to their root, and accept only
parameter tuples with a sign change in the interval."""

import itertools
import math

import mpmath
import pytest
from scipy.optimize import bisect

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

# mpmath computes the reference values with this many decimal digits.
_MPMATH_DIGITS = 50

# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; a test evaluates the formulas at 1/16 of that
# narrowed width from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


def _mpmath_tukey_lambda_quantile(p: mpmath.mpf, lambda_: float) -> mpmath.mpf:
    """Return the quantile of Tukey's lambda distribution at the probability `p`."""
    return (p**lambda_ - (1 - p) ** lambda_) / mpmath.mpf(lambda_)


def _mpmath_normal_quantile(p: mpmath.mpf) -> mpmath.mpf:
    """Return the normal quantile at the probability `p`: the ``y`` at which the logarithm of mpmath's normal CDF equals
    ``log(p)``."""
    if p > 0.5:
        return -_mpmath_normal_quantile(1 - p)
    else:
        # Phi(y) <= exp(-y^2/2)/2 for y <= 0, so the quantile lies at or above `start`.
        start = -mpmath.sqrt(-2 * mpmath.log(2 * p))
        return mpmath.findroot(lambda y: mpmath.log(mpmath.ncdf(y)) - mpmath.log(p), (start, start + 0.5))


def _mpmath_gumbel_quantile(p: mpmath.mpf) -> mpmath.mpf:
    """Return the quantile of the Gumbel distribution at the probability `p`."""
    return -mpmath.log(-mpmath.log(p))


def _mpmath_logit(p: mpmath.mpf) -> mpmath.mpf:
    """Return the logit of the probability `p`."""
    return mpmath.log(p / (1 - p))


def _mpmath_generalized_extreme_value_quantile(p: mpmath.mpf, xi: float) -> mpmath.mpf:
    """Return the quantile of the generalized extreme value distribution at the probability `p`, for ``xi != 0``."""
    if p == 0:
        minus_log_p = mpmath.inf
    else:
        minus_log_p = -mpmath.log(p)
    return (minus_log_p ** (-mpmath.mpf(xi)) - 1) / mpmath.mpf(xi)


# _MPMATH_QUANTILE_FUNCTIONS maps each formula number to the formula's quantile function in mpmath.
_MPMATH_QUANTILE_FUNCTIONS = {
    (2, 10, 1): _mpmath_tukey_lambda_quantile,
    (2, 10, 2): _mpmath_normal_quantile,
    (2, 10, 3): _mpmath_gumbel_quantile,
    (2, 10, 4): _mpmath_logit,
    (2, 10, 5): _mpmath_generalized_extreme_value_quantile,
}


def test_the_mpmath_quantile_functions_name_every_quantile_function_formula():
    """`_MPMATH_QUANTILE_FUNCTIONS` names exactly the formulas of the category "Quantile functions"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:2] == (2, 10)
    }

    # --- assert -----------------------
    assert set(_MPMATH_QUANTILE_FUNCTIONS) == formula_numbers_in_category


@pytest.mark.parametrize("formula_number, mpmath_quantile", _MPMATH_QUANTILE_FUNCTIONS.items())
@pytest.mark.parametrize("c", [0.0, 0.01])
def test_formula_agrees_with_mpmath(formula_number, mpmath_quantile, c):
    """At each recipe's first, middle and last tuple, the formula is within 1e-14 of mpmath, relative to its largest
    value on the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b = candidate.a, candidate.b
        *shape_params, d1, d2 = candidate.id.param_values
        tolerance = 1e-14 * candidate.xc_fun(b, 0.0)
        for x in (a, 0.75 * a + 0.25 * b, 0.5 * (a + b), 0.25 * a + 0.75 * b, b):
            with mpmath.workdps(_MPMATH_DIGITS):
                # 1 - d2 is exact here, while the upper bound b is its rounded value
                value_at_a, value_at_b, value_at_x = (
                    mpmath_quantile(p, *shape_params) for p in (mpmath.mpf(d1), 1 - mpmath.mpf(d2), mpmath.mpf(x))
                )
                expected = float(value_at_x - (value_at_a + value_at_b) / 2 + c)
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=0.0, abs=tolerance), (candidate.id, x)


@pytest.mark.parametrize("formula_number", _MPMATH_QUANTILE_FUNCTIONS)
@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_next_to_its_root(formula_number, c):
    """Every candidate is negative just left of its root and positive just right of it, at a distance of ``2^-44`` of
    the interval's width, or at the bound if that is closer."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = bisect(candidate.xc_fun, candidate.a, candidate.b, args=(c,), xtol=2.0**-60)
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        assert candidate.xc_fun(max(candidate.a, root - distance), c) < 0.0, candidate.id
        assert candidate.xc_fun(min(candidate.b, root + distance), c) > 0.0, candidate.id


@pytest.mark.parametrize("formula_number", _MPMATH_QUANTILE_FUNCTIONS)
def test_param_conditions_accept_only_finite_values_of_opposite_sign_at_the_bounds(formula_number):
    """On a grid of parameter values, which holds distances of 0 and distances that sum to 1 or more, the parameter
    conditions accept only tuples whose values at the 2 bounds are finite and, at ``c = 0``, of opposite sign."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    distances = [0.0, 2.0**-60, 2.0**-53, 2.0**-20, 0.25, 0.5, 0.75]
    if "lambda_" in formula.param_names:
        shape_param_tuples = [(lambda_,) for lambda_ in (-3.0, -0.1, 0.0, 0.1, 1.0, 1.5, 2.0, 100.0)]
    elif "xi" in formula.param_names:
        shape_param_tuples = [(xi,) for xi in (-3.0, -0.1, 0.0, 0.1, 3.0)]
    else:
        shape_param_tuples = [()]
    grid = [
        (*shape_params, d1, d2) for shape_params, d1, d2 in itertools.product(shape_param_tuples, distances, distances)
    ]

    # --- act --------------------------
    accepted_on_grid = [t for t in grid if formula.is_param_tuple_valid(*t)]

    # --- assert -----------------------
    assert 0 < len(accepted_on_grid) < len(grid)
    for param_values in accepted_on_grid:
        f = formula.bind_xc_fun(param_values)
        a, b = formula.interval_bounds(*param_values)
        assert -math.inf < f(a, 0.0) < 0.0 < f(b, 0.0) < math.inf, param_values
