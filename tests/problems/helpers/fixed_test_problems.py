"""This module reads and writes `fixed_test_problems.csv`, which holds the fixed test problems of each formula: the few
test problems at which the tests of the formula evaluate it.

The tests of a formula don't take its test problems from its recipes, so a change to a recipe breaks no test of the
formula itself. `scripts/update_precomputed_data.py` picks the test problems and writes them with this module.

The file has 1 row per test problem, sorted by stable id. Its columns are:

- ``stable_id``: the formula's `Formula.stable_id`, so that a change of `Formula.number` changes no row;
- ``param_values``: the parameter values in the order of `Formula.param_names`, separated by spaces, and empty for a
  formula without parameters. Each value is written with enough digits to read back the same float.
"""

import csv
import functools
from collections.abc import Iterable
from pathlib import Path

from sunnbear._core.problems.core import CandidateTestProblem, Formula

_FILE_PATH = Path(__file__).with_name("fixed_test_problems.csv")

# With True, `load_fixed_test_problems` returns every test problem of a formula's recipes. `tests/conftest.py` sets this
# to True when pytest gets the option `--include-slow-tests`.
needs_every_test_problem = False


# ==================================================================================================
#  Main API
# ==================================================================================================
def load_fixed_test_problems(formula: Formula, *, needs_validation: bool = True) -> list[CandidateTestProblem]:
    """Return the formula's test problems from the file.

    With pytest's option `--include-slow-tests`, the result holds every test problem of the formula's recipes.

    Args:
        needs_validation: Whether to check that the formula accepts the test problems. The check evaluates the formula,
            which compiles the functions that it calls. Over many formulas, this takes about 30 seconds.

    Raises:
        ValueError: If the file has no test problem of the formula, or if `needs_validation` is True and the file
            has one that the formula rejects.
    """
    if needs_every_test_problem:
        return list(formula.build_all_candidates())
    else:
        how_to_write_rows = (
            "Write its rows with `uv run python -m scripts.update_precomputed_data "
            f"{formula.format_number(formula.number)}`."
        )
        param_tuples = _read_param_tuples_by_stable_id(_FILE_PATH).get(formula.stable_id, [])
        if not param_tuples:
            raise ValueError(f"{_FILE_PATH.name} has no test problem of {formula.label}. {how_to_write_rows}")
        test_problems = [formula.build_candidate(param_values) for param_values in param_tuples]
        if needs_validation:
            for test_problem in test_problems:
                if not formula.check_param_tuple_validity(*test_problem.id.param_values):
                    raise ValueError(
                        f"{_FILE_PATH.name} has the test problem {test_problem.id}, whose parameter values the formula "
                        f"rejects. {how_to_write_rows}"
                    )
        return test_problems


def stable_ids_with_fixed_test_problems() -> set[str]:
    """Return the stable id of each formula that has a test problem in the file."""
    return set(_read_param_tuples_by_stable_id(_FILE_PATH))


def write_fixed_test_problems(test_problems: Iterable[CandidateTestProblem]) -> None:
    """Write the test problems to the file, in the given order per formula.

    The given test problems replace all rows of their formulas in the file. The rows of other formulas stay as they are.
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
