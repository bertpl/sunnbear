"""`fixed_test_problems.csv` holds valid test problems of every shipped formula, and the functions that read and write
the file keep each parameter value exactly."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.class_origin import is_sunnbear_module
from tests.problems.helpers import fixed_test_problems
from tests.problems.helpers.example_formulas import ExampleCubic, ExampleOddPower
from tests.problems.helpers.fixed_test_problems import (
    load_fixed_test_problems,
    stable_ids_with_fixed_test_problems,
    write_fixed_test_problems,
)


# ==================================================================================================
#  The file
# ==================================================================================================
def test_every_formula_has_valid_fixed_test_problems(monkeypatch):
    """The file has test problems of exactly the shipped formulas, and each formula accepts its own."""
    # --- arrange ----------------------
    monkeypatch.setattr(fixed_test_problems, "needs_every_test_problem", False)
    formulas = [formula for formula in FormulaRegistry.formulas() if is_sunnbear_module(type(formula).__module__)]
    stable_ids_in_file = stable_ids_with_fixed_test_problems()

    # --- act / assert -----------------
    formulas_without_rows = [formula.label for formula in formulas if formula.stable_id not in stable_ids_in_file]
    assert formulas_without_rows == [], "Run `make precomputed-data`."
    assert stable_ids_in_file - {formula.stable_id for formula in formulas} == set(), (
        "delete the rows of the formulas that sunnbear no longer has"
    )
    for formula in formulas:
        load_fixed_test_problems(formula)  # this call raises if the formula rejects a test problem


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


def test_loading_returns_every_test_problem_with_the_option_for_slow_tests(empty_fixed_test_problems_file, monkeypatch):
    """When `needs_every_test_problem` is True, `load_fixed_test_problems` returns every test problem of the formula's
    recipes."""
    # --- arrange ----------------------
    formula = ExampleCubic()
    monkeypatch.setattr(fixed_test_problems, "needs_every_test_problem", True)

    # --- act / assert -----------------
    assert load_fixed_test_problems(formula) == list(formula.build_all_candidates())
