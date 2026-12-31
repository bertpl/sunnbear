"""`scripts/generate_fixed_test_problems.py` picks test problems that reach evenly spread values of each parameter, and
writes them for the given formulas."""

import sys

import pytest

from tests.problems.helpers.example_formulas import ExampleCubic
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems


@pytest.mark.parametrize(
    "values, expected_values",
    [
        pytest.param((3.0, 0.0, 8.0, 5.0, 4.0, 1.0, 2.0, 7.0, 6.0), [0.0, 2.0, 4.0, 6.0, 8.0], id="9_candidates"),
        pytest.param((1.0,), [1.0], id="1_candidate"),
    ],
)
def test_the_picked_test_problems_reach_5_evenly_spread_values_of_each_parameter(
    fixed_test_problems_script, values, expected_values
):
    """The candidates with the 5 evenly spread values are picked, each once, and a single candidate is always picked."""
    # --- arrange ----------------------
    formula = ExampleCubic()
    candidates = [formula.build_candidate((value,)) for value in values]

    # --- act --------------------------
    picked_test_problems = fixed_test_problems_script.pick_test_problems(candidates)

    # --- assert -----------------------
    assert sorted(test_problem.id.param_values[0] for test_problem in picked_test_problems) == expected_values


def test_the_script_writes_test_problems_of_the_given_formula(
    fixed_test_problems_script, empty_fixed_test_problems_file, monkeypatch, capsys
):
    """Run with a formula's number, the script writes test problems of that formula, and prints which formula it is."""
    # --- arrange ----------------------
    monkeypatch.setattr(sys, "argv", ["generate_fixed_test_problems", "99.801"])

    # --- act --------------------------
    fixed_test_problems_script.main()

    # --- assert -----------------------
    param_values = [test_problem.id.param_values[0] for test_problem in load_fixed_test_problems(ExampleCubic())]
    assert min(param_values) == 0.0
    assert max(param_values) == 1.0
    assert "ExampleCubic (99.801): 5 test problems" in capsys.readouterr().out
