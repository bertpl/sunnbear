"""This module reads and writes `fixed_test_problems.csv`, which holds the test problems that a formula is tested at.

The tests of a formula don't take its test problems from its recipes, so a change to a recipe breaks no test of the
formula itself. `scripts/generate_fixed_test_problems.py` picks the test problems and writes them with this module.

The file has 1 row per test problem, sorted by stable id. Its columns are:

- ``stable_id``: the formula's `Formula.stable_id`, so that a new number for the formula changes no row;
- ``param_values``: the parameter values in the order of `Formula.param_names`, separated by spaces, and empty for a
  formula without parameters. Each value has as many digits as reading back the same float needs.
"""

import csv
import functools
from collections.abc import Iterable
from pathlib import Path

from sunnbear._core.problems.core import CandidateTestProblem, Formula

_FILE_PATH = Path(__file__).with_name("fixed_test_problems.csv")

# With True, `load_fixed_test_problems` returns every test problem of a formula's recipes. `tests/conftest.py` sets this
# to True when pytest gets the option `--include-slow-tests`.
returns_every_test_problem = False


# ==================================================================================================
#  Main API
# ==================================================================================================
def load_fixed_test_problems(formula: Formula) -> list[CandidateTestProblem]:
    """Return the formula's test problems from the file.

    With pytest's option `--include-slow-tests`, the result is not limited to the file: it holds every test problem of
    the formula's recipes.

    Raises:
        ValueError: If the file has no test problem of the formula, or has one that the formula rejects.
    """
    if returns_every_test_problem:
        return list(formula.build_all_candidates())
    else:
        param_tuples = _read_param_tuples_by_stable_id(_FILE_PATH).get(formula.stable_id, [])
        if not param_tuples:
            raise ValueError(f"{_FILE_PATH.name} has no test problem of {formula.label}. {_how_to_write_rows(formula)}")
        test_problems = [formula.build_candidate(param_values) for param_values in param_tuples]
        for test_problem in test_problems:
            if not formula.check_param_tuple_validity(*test_problem.id.param_values):
                raise ValueError(
                    f"{_FILE_PATH.name} has the test problem {test_problem.id}, whose parameter values the formula "
                    f"rejects. {_how_to_write_rows(formula)}"
                )
        return test_problems


def has_fixed_test_problems(formula: Formula) -> bool:
    """Return whether the file has a test problem of the formula."""
    return formula.stable_id in _read_param_tuples_by_stable_id(_FILE_PATH)


def write_fixed_test_problems(test_problems: Iterable[CandidateTestProblem]) -> None:
    """Write the test problems to the file, in the given order per formula.

    They replace all rows of their formulas. The rows of other formulas stay as they are.
    """
    new_param_tuples_by_stable_id: dict[str, list[tuple[float, ...]]] = {}
    for test_problem in test_problems:
        param_tuples = new_param_tuples_by_stable_id.setdefault(test_problem.formula.stable_id, [])
        param_tuples.append(test_problem.id.param_values)

    param_tuples_by_stable_id = _read_param_tuples_by_stable_id(_FILE_PATH) | new_param_tuples_by_stable_id
    with _FILE_PATH.open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["stable_id", "param_values"])
        for stable_id, param_tuples in sorted(param_tuples_by_stable_id.items()):
            for param_values in param_tuples:
                writer.writerow([stable_id, " ".join(repr(float(value)) for value in param_values)])
    _read_param_tuples_by_stable_id.cache_clear()


# ==================================================================================================
#  Helpers
# ==================================================================================================
@functools.cache
def _read_param_tuples_by_stable_id(path: Path) -> dict[str, list[tuple[float, ...]]]:
    """Return the parameter values of each row of the file, by the stable id of the formula."""
    param_tuples_by_stable_id: dict[str, list[tuple[float, ...]]] = {}
    with path.open(newline="") as file:
        for row in csv.DictReader(file):
            param_values = tuple(float(value) for value in row["param_values"].split())
            param_tuples_by_stable_id.setdefault(row["stable_id"], []).append(param_values)
    return param_tuples_by_stable_id


def _how_to_write_rows(formula: Formula) -> str:
    """Return the sentence of an error message that says how to write the formula's rows."""
    number = formula.format_number(formula.number)
    return f"Write its rows with `uv run python -m scripts.generate_fixed_test_problems {number}`."
