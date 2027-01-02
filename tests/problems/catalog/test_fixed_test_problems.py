"""`fixed_test_problems.csv` holds valid test problems of every shipped formula, and the functions that read and write
the file keep each parameter value exactly."""

import math

import pytest

from sunnbear._core.problems.core import CandidateTestProblem, FormulaRegistry
from sunnbear._core.utils.class_origin import is_sunnbear_module
from tests.problems.helpers.example_formulas import ExampleCubic, ExampleOddPower
from tests.problems.helpers.fixed_test_problems import (
    load_fixed_test_problems,
    stable_ids_with_fixed_test_problems,
    write_fixed_test_problems,
)

_SHIPPED_FORMULAS = [formula for formula in FormulaRegistry.formulas() if is_sunnbear_module(type(formula).__module__)]


# ==================================================================================================
#  The file
# ==================================================================================================
def test_every_formula_has_valid_fixed_test_problems():
    """The file has test problems of exactly the shipped formulas, and each formula accepts its own."""
    # --- arrange ----------------------
    stable_ids_in_file = stable_ids_with_fixed_test_problems()

    # --- act / assert -----------------
    formulas_without_rows = [
        formula.label for formula in _SHIPPED_FORMULAS if formula.stable_id not in stable_ids_in_file
    ]
    assert formulas_without_rows == [], "Run `make precomputed-data`."
    assert stable_ids_in_file - {formula.stable_id for formula in _SHIPPED_FORMULAS} == set(), (
        "delete the rows of the formulas that sunnbear no longer has"
    )
    for formula in _SHIPPED_FORMULAS:
        load_fixed_test_problems(formula)  # this call raises if the formula rejects a test problem


@pytest.mark.parametrize(
    "formula",
    # category 1 reproduces published test problems as they are, and some of these have no sign change
    [formula for formula in _SHIPPED_FORMULAS if formula.number[0] in (2, 3)],
    ids=lambda formula: formula.format_number(formula.number),
)
def test_fixed_test_problems_have_opposite_signs_at_the_bounds(formula):
    """At ``c = 0``, each fixed test problem is negative at one bound of its interval and positive at the other."""
    # --- act / assert -----------------
    for test_problem in load_fixed_test_problems(formula):
        value_at_a, value_at_b = (_value_or_infinity(test_problem, x) for x in (test_problem.a, test_problem.b))
        assert min(value_at_a, value_at_b) < 0.0 < max(value_at_a, value_at_b), test_problem.id


# ==================================================================================================
#  Reading and writing
# ==================================================================================================
def test_a_parameter_value_is_read_as_the_float_that_was_written(empty_fixed_test_problems_file):
    """Reading gives back the same float for values that need all digits, for the smallest positive float64 and for
    the largest float64."""
    # --- arrange ----------------------
    formula = ExampleCubic()
    values = [0.1, 1.0 / 3.0, 0.1 + 0.2, -math.pi, 2.0**-0.35, 1e22, 5e-324, 1.7976931348623157e308, -0.0]

    # --- act --------------------------
    write_fixed_test_problems([formula.build_candidate((value,)) for value in values])

    # --- assert -----------------------
    read_values = [test_problem.id.param_values[0] for test_problem in load_fixed_test_problems(formula)]
    assert [value.hex() for value in read_values] == [value.hex() for value in values]


def test_writing_replaces_the_rows_of_the_given_formulas_only(empty_fixed_test_problems_file):
    """Writing the test problems of 1 formula replaces its rows, and leaves the rows of another formula as they are."""
    # --- arrange ----------------------
    cubic, odd_power = ExampleCubic(), ExampleOddPower()
    odd_power_test_problems = list(odd_power.build_all_candidates()[:2])
    write_fixed_test_problems([cubic.build_candidate((0.0,)), cubic.build_candidate((1.0,)), *odd_power_test_problems])

    # --- act --------------------------
    write_fixed_test_problems([cubic.build_candidate((0.5,))])

    # --- assert -----------------------
    assert [test_problem.id.param_values for test_problem in load_fixed_test_problems(cubic)] == [(0.5,)]
    assert load_fixed_test_problems(odd_power) == odd_power_test_problems


def test_loading_a_formula_without_rows_raises(empty_fixed_test_problems_file):
    """`load_fixed_test_problems` raises for a formula without rows, and says how to write them."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"no test problem of ExampleCubic.*update_precomputed_data 99\.801"):
        load_fixed_test_problems(ExampleCubic())


def test_loading_a_test_problem_that_the_formula_rejects_raises(empty_fixed_test_problems_file):
    """`load_fixed_test_problems` raises where a formula's conditions reject a row, unless `needs_validation` is
    False."""
    # --- arrange ----------------------
    formula = ExampleOddPower()
    write_fixed_test_problems([formula.build_candidate((2.0,))])

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="whose parameter values the formula rejects"):
        load_fixed_test_problems(formula)
    assert len(load_fixed_test_problems(formula, needs_validation=False)) == 1


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _value_or_infinity(test_problem: CandidateTestProblem, x: float) -> float:
    """Return the function's value at `x` and ``c = 0``, or infinity where it overflows.

    On overflow, a numba-compiled formula returns infinity, while plain Python raises. The infinity returned here is
    positive, because every formula that overflows at a bound does so at a positive value.
    """
    try:
        return test_problem.xc_fun(x, 0.0)
    except OverflowError:
        return math.inf
