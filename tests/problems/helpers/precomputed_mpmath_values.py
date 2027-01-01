"""This module reads and writes the files `precomputed_mpmath_values.json`, which hold mpmath's values of the formulas.

`test_formula_agrees_with_mpmath` compares each formula with these values, because computing them in every test run
would take far longer than evaluating the formulas. ``make precomputed-data`` computes the values.

Each family of formulas has 1 file, beside its module `mpmath_comparison_specs`. The file holds a JSON object
whose keys are the formulas' stable ids (`Formula.stable_id`), and has 1 line per value of mpmath.

The parameter values are stored as floats, not as expressions such as ``2^9.6``, because evaluating an expression can
give another last digit on another platform.
"""

import functools
import json
import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Self

import sunnbear._core.problems.catalog as catalog
import tests.problems.catalog as catalog_tests
from sunnbear._core.problems.core import CandidateTestProblem, Formula, FormulaRegistry

from .mpmath_comparison import MpmathComparisonSpec, MpmathValue

_CATALOG_TESTS_PATH = Path(catalog_tests.__file__).parent
_FILE_NAME = "precomputed_mpmath_values.json"
# The x-values are computed again to check a file. On another platform, they can differ from those in the file by a
# rounding error, up to this relative difference.
_ROUNDING_ERROR_RTOL = 1e-12


# ==================================================================================================
#  PrecomputedMpmathValues
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class PrecomputedMpmathValues:
    """`PrecomputedMpmathValues` holds mpmath's values of 1 formula at its fixed test problems.

    Attributes:
        mpmath_function_hash: The `MpmathComparisonSpec.mpmath_function_hash` of the function that computed the values.
        is_compared_at_c_0_only: The `MpmathComparisonSpec.is_compared_at_c_0_only` of the values' spec.
        values_by_param_values: The values of each fixed test problem, by its parameter values.
    """

    mpmath_function_hash: str
    is_compared_at_c_0_only: bool
    values_by_param_values: Mapping[tuple[float, ...], tuple[MpmathValue, ...]]

    def is_stale(self, spec: MpmathComparisonSpec, test_problems: Iterable[CandidateTestProblem]) -> bool:
        """Return whether the values have to be computed again, for this spec and these fixed test problems.

        The values are stale if the code of the spec's function or the spec's `is_compared_at_c_0_only` changed, or if
        they belong to other parameter values or x-values. The check computes nothing with the spec's function.

        The check takes the values of ``c`` from the precomputed values, because computing them again is slow, as
        `MpmathComparisonSpec.compute_c_values` says. So it can't detect that a c-range changed.
        """
        if self.mpmath_function_hash != spec.mpmath_function_hash():
            return True
        if self.is_compared_at_c_0_only != spec.is_compared_at_c_0_only:
            return True
        test_problems_by_param_values = {test_problem.id.param_values: test_problem for test_problem in test_problems}
        if self.values_by_param_values.keys() != test_problems_by_param_values.keys():
            return True
        for param_values, test_problem in test_problems_by_param_values.items():
            mpmath_values = self.values_by_param_values[param_values]
            c_values = dict.fromkeys(mpmath_value.c for mpmath_value in mpmath_values)
            if self._has_other_x_or_c(mpmath_values, spec.x_and_c_values(test_problem, c_values)):
                return True
        return False

    def to_json_values(self) -> dict[str, Any]:
        """Return these values as JSON values, which `from_json_values` converts back."""
        return {
            "mpmath_function_hash": self.mpmath_function_hash,
            "is_compared_at_c_0_only": self.is_compared_at_c_0_only,
            "test_problems": [
                {"param_values": list(param_values), "mpmath_values": [value._asdict() for value in mpmath_values]}
                for param_values, mpmath_values in self.values_by_param_values.items()
            ],
        }

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _has_other_x_or_c(
        mpmath_values: tuple[MpmathValue, ...], x_and_c_values: tuple[tuple[float, float], ...]
    ) -> bool:
        """Return whether the values' pairs ``(x, c)`` differ from the given ones by more than a rounding error."""
        if len(mpmath_values) != len(x_and_c_values):
            return True
        for mpmath_value, (x, c) in zip(mpmath_values, x_and_c_values, strict=True):
            for precomputed_value, expected_value in ((mpmath_value.x, x), (mpmath_value.c, c)):
                if not math.isclose(precomputed_value, expected_value, rel_tol=_ROUNDING_ERROR_RTOL):
                    return True
        return False

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def compute(cls, spec: MpmathComparisonSpec, test_problems: Iterable[CandidateTestProblem]) -> Self:
        """Compute mpmath's values of the spec's formula at these test problems."""
        return cls(
            mpmath_function_hash=spec.mpmath_function_hash(),
            is_compared_at_c_0_only=spec.is_compared_at_c_0_only,
            values_by_param_values={
                test_problem.id.param_values: spec.compute_mpmath_values(test_problem) for test_problem in test_problems
            },
        )

    @classmethod
    def from_json_values(cls, json_values: dict[str, Any]) -> Self:
        """Return the values rebuilt from the JSON values of `to_json_values`."""
        return cls(
            mpmath_function_hash=json_values["mpmath_function_hash"],
            is_compared_at_c_0_only=json_values["is_compared_at_c_0_only"],
            values_by_param_values={
                tuple(test_problem["param_values"]): tuple(
                    MpmathValue(**mpmath_value) for mpmath_value in test_problem["mpmath_values"]
                )
                for test_problem in json_values["test_problems"]
            },
        )


# ==================================================================================================
#  The files
# ==================================================================================================
@functools.cache
def load_precomputed_mpmath_values() -> Mapping[str, PrecomputedMpmathValues]:
    """Return the values of every formula, by stable id. The files are read once per process."""
    return {
        stable_id: PrecomputedMpmathValues.from_json_values(json_values)
        for path in _CATALOG_TESTS_PATH.rglob(_FILE_NAME)
        for stable_id, json_values in json.loads(path.read_text()).items()
    }


def write_precomputed_mpmath_values(values_by_stable_id: Mapping[str, PrecomputedMpmathValues]) -> None:
    """Write the files of all families, which then hold only these formulas.

    The file of a family without any of these formulas is deleted.
    """
    json_values_by_path: dict[Path, dict[str, Any]] = {path: {} for path in _CATALOG_TESTS_PATH.rglob(_FILE_NAME)}
    for formula in FormulaRegistry.formulas():
        if formula.stable_id in values_by_stable_id:
            json_values_of_family = json_values_by_path.setdefault(_find_path_of_family_file(formula), {})
            json_values_of_family[formula.stable_id] = values_by_stable_id[formula.stable_id].to_json_values()
    for path, json_values_of_family in json_values_by_path.items():
        if json_values_of_family:
            path.write_text(f"{_format_json(dict(sorted(json_values_of_family.items())))}\n")
        else:
            path.unlink()
    load_precomputed_mpmath_values.cache_clear()


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _find_path_of_family_file(formula: Formula) -> Path:
    """Return the path of the file that holds the formula.

    The tests' folders mirror the folders of the catalog. The search starts at the tests' folder that mirrors the
    formula's own folder, and moves up to the first folder that has a module `mpmath_comparison_specs`. The file is in
    that folder.

    Raises:
        ValueError: If no such folder exists.
    """
    folder_in_catalog = Path(*type(formula).__module__.removeprefix(f"{catalog.__name__}.").split(".")).parent
    for folder in (folder_in_catalog, *folder_in_catalog.parents):
        if (_CATALOG_TESTS_PATH / folder / "mpmath_comparison_specs.py").exists():
            return _CATALOG_TESTS_PATH / folder / _FILE_NAME
    raise ValueError(f"No folder above {folder_in_catalog} has a module `mpmath_comparison_specs`.")


def _format_json(json_values: Any, indent: str = "") -> str:
    """Return the JSON text, with 1 line for each list or object that holds no other list or object.

    A changed value is then 1 changed line in a diff. `json.dumps` can't write this layout: with its argument `indent`,
    it puts every number on its own line.
    """
    if isinstance(json_values, dict):
        opening, closing = "{", "}"
        items = [(f"{json.dumps(key)}: ", value) for key, value in json_values.items()]
    elif isinstance(json_values, list):
        opening, closing = "[", "]"
        items = [("", value) for value in json_values]
    else:
        return json.dumps(json_values)
    if any(isinstance(value, dict | list) for _, value in items):
        lines = [f"{indent}  {key_text}{_format_json(value, f'{indent}  ')}" for key_text, value in items]
        return f"{opening}\n{',\n'.join(lines)}\n{indent}{closing}"
    else:
        return json.dumps(json_values)
