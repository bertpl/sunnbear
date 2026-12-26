"""The formulas of the modified Bessel functions agree with mpmath, and change sign at their root."""

import math

import mpmath
import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation import check2_c_range_calibration
from sunnbear._core.problems.catalog.c02_standard_function_families.c07_special_functions.c06_bessel_functions import (
    f04_modified_bessel_function_of_the_2nd_kind,
)
from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position

_FIRST_KIND_NUMBER = (2, 7, 6, 3)
_SECOND_KIND_NUMBER = (2, 7, 6, 4)


@pytest.mark.parametrize(
    "formula_number, mpmath_function", [(_FIRST_KIND_NUMBER, mpmath.besseli), (_SECOND_KIND_NUMBER, mpmath.besselk)]
)
@pytest.mark.parametrize("c_over_r", [0.0, 0.25, -0.25])
def test_formula_agrees_with_mpmath(formula_number, mpmath_function, c_over_r):
    """At each recipe's first, middle and last tuple, the formula agrees with mpmath within a relative error of
    1e-12, at x-values from the bounds to a relative distance of ``10^-9`` from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b = candidate.a, candidate.b
        nu, r = candidate.id.param_values[:2]
        c = c_over_r * r
        root = r + c
        for x in (a, 0.5 * (a + root), root * (1.0 - 1e-9), root * (1.0 + 1e-9), 0.5 * (root + b), b):
            with mpmath.workdps(60):
                y = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
                expected = float(mpmath_function(nu, y) - mpmath_function(nu, mpmath.mpf(r)))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("formula_number", [_FIRST_KIND_NUMBER, _SECOND_KIND_NUMBER])
def test_formula_has_opposite_signs_at_the_floats_next_to_its_root(formula_number):
    """At ``c = 0``, every candidate is 0 at its root, and at each of the 2 floats next to the root it has the same sign
    as at the bound on that side."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r = candidate.id.param_values[1]
        assert candidate.xc_fun(r, 0.0) == 0.0, candidate.id
        for x, bound in ((math.nextafter(r, 0.0), candidate.a), (math.nextafter(r, math.inf), candidate.b)):
            assert candidate.xc_fun(x, 0.0) != 0.0, candidate.id
            assert (candidate.xc_fun(x, 0.0) > 0.0) == (candidate.xc_fun(bound, 0.0) > 0.0), candidate.id


def test_square_of_the_highest_value_of_the_first_kind_stays_finite():
    """Every candidate's highest value, at the upper bound and the lowest possible ``c``, has a finite square."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FIRST_KIND_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        highest_value = candidate.xc_fun(candidate.b, -candidate.id.param_values[1])
        assert math.isfinite(highest_value * highest_value), candidate.id


@pytest.mark.parametrize(
    "nu, r, a, b, is_valid",
    [
        # the upper bound of the interval limits the c-range, because the root stays below it
        (50.0, 1.0, 0.5, 8.0, True),
        (50.0, 1.0, 0.25, 8.0, False),
        # the ratio between the 2 sides of the c-range limits its positive side
        (30.0, 2.0**-5, 2.0**-7, 1024.0, True),
        (30.0, 2.0**-6, 2.0**-7, 1024.0, False),
    ],
)
def test_second_kind_is_valid_only_where_its_values_stay_within_the_limit_over_the_c_range(nu, r, a, b, is_valid):
    """A parameter tuple is valid only if the function stays within 1e150 at the lower bound over its whole c-range."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_SECOND_KIND_NUMBER)
    xc_fun = formula.bind_xc_fun((nu, r, a, b))

    # --- act --------------------------
    c_range = check2_c_range_calibration.calibrate_c_range(xc_fun, a, b, mc_tuples=load_mc_tuples(max(MCTuplesSize)))

    # --- assert -----------------------
    assert xc_fun(a, 0.0) <= 1e150
    assert (xc_fun(a, c_range.c_max) <= 1e150) == is_valid
    assert formula.is_param_tuple_valid(nu, r, a, b) == is_valid


def test_second_kind_repeats_the_constants_of_the_c_range_calibration():
    """The formula's 2 constants that limit its c-range equal those of the calibration."""
    # --- arrange ----------------------
    formula_module, calibration_module = f04_modified_bessel_function_of_the_2nd_kind, check2_c_range_calibration

    # --- assert -----------------------
    assert formula_module._MIN_ENDPOINT_VALUE_RATIO == calibration_module.MIN_ENDPOINT_VALUE_RATIO
    assert formula_module._MAX_LOG2_SIDE_RATIO == calibration_module.MAX_LOG2_SIDE_RATIO
