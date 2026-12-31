"""`scripts/generate_fixed_test_problems.py` picks test problems that reach evenly spread values of each parameter, and
writes them for the formulas that it is given."""

import sys

from tests.problems.helpers import fixed_test_problems
from tests.problems.helpers.example_formulas import ExampleCubic
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems


def test_the_picked_test_problems_reach_5_evenly_spread_values_of_each_parameter(fixed_test_problems_script):
    """Of the candidates with a 1st parameter from 0 to 8, those with 0, 2, 4, 6 and 8 are picked, each once."""
    # --- arrange ----------------------
    formula = ExampleCubic()
    candidates = [formula.build_candidate((float(value),)) for value in (3, 0, 8, 5, 4, 1, 2, 7, 6)]

    # --- act --------------------------
    picked = fixed_test_problems_script.pick_test_problems(candidates)

    # --- assert -----------------------
    assert sorted(test_problem.id.param_values for test_problem in picked) == [(0.0,), (2.0,), (4.0,), (6.0,), (8.0,)]


def test_a_formula_with_1_candidate_gets_that_one(fixed_test_problems_script):
    """The only candidate of a formula is picked, although no parameter has several values."""
    # --- arrange ----------------------
    candidates = [ExampleCubic().build_candidate((1.0,))]

    # --- act / assert -----------------
    assert fixed_test_problems_script.pick_test_problems(candidates) == candidates


def test_the_script_writes_the_given_formula(fixed_test_problems_script, tmp_path, monkeypatch, capsys):
    """Run with a formula's number, the script writes test problems of that formula, and prints which one it wrote."""
    # --- arrange ----------------------
    path = tmp_path / "fixed_test_problems.csv"
    path.write_text("stable_id,param_values\n")
    monkeypatch.setattr(fixed_test_problems, "_FILE_PATH", path)
    monkeypatch.setattr(fixed_test_problems, "returns_every_test_problem", False)
    monkeypatch.setattr(ExampleCubic, "stable_id", "cubic")
    monkeypatch.setattr(sys, "argv", ["generate_fixed_test_problems", "99.801"])

    # --- act --------------------------
    fixed_test_problems_script.main()

    # --- assert -----------------------
    param_values = [test_problem.id.param_values[0] for test_problem in load_fixed_test_problems(ExampleCubic())]
    assert min(param_values) == 0.0
    assert max(param_values) == 1.0
    assert "ExampleCubic (99.801): 5 test problems" in capsys.readouterr().out
