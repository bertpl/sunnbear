"""Compute the outputs of every shipped formula of 1 version of sunnbear, and write them to a JSON file.

`scripts/pre_check_formulas.py` runs this script twice, once in a copy of an earlier version and once in the checkout,
and compares the 2 files. Each version runs its own copy of this script, so that each one computes its outputs with its
own code.

The checkout's `load_formula_outputs` reads both files. So a change of the file's schema, or of the points at which the
functions are evaluated, can make a comparison with an earlier version fail, or report changes that no formula has.

The outputs of a formula (`FormulaOutputs`) are:

- the number of parameter tuples of each of its recipes, and how many of those the formula accepts;
- for each of its candidate test problems, the interval, the c-range and the function's values at a few points
  (`CandidateOutputs`).

On 1 machine, the same code gives the same bits, so any difference between 2 files comes from a difference in the code.

Usage, from the root folder of the version, with the version's folder `src` first on the import path:

    PYTHONPATH=src uv run python -m scripts.formula_outputs <path of the JSON file>

Run it as a module, with `-m`: as a file, it can't import from `tests/`.
"""

import argparse
import json
import math
from collections.abc import Iterable, Mapping
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Self

import max_div

import sunnbear
from sunnbear._core.problems.core import CandidateTestProblem, CRange, Formula, FormulaRegistry, ParamRecipe
from sunnbear._core.problems.core.precomputed_param_tuples import PrecomputedParamTuplesStore
from sunnbear._core.utils.class_origin import is_sunnbear_module
from tests.problems.helpers.c_range import c_range_or_rejection_reason

_ROOT_FOLDER = Path(__file__).resolve().parents[1]


def main() -> None:
    """Write the outputs of every shipped formula to the file given on the command line.

    Raises:
        RuntimeError: If the imported sunnbear is not the one beside this script.
    """
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", type=Path, help="the JSON file to write")
    args = parser.parse_args()
    # without this check, a wrong import path would compare a version with itself, and find no changes
    if not Path(sunnbear.__file__).resolve().is_relative_to(_ROOT_FOLDER):
        raise RuntimeError(f"sunnbear is imported from {sunnbear.__file__}, not from {_ROOT_FOLDER}.")
    save_formula_outputs(args.path, compute_formula_outputs(shipped_formulas()))


# ==================================================================================================
#  RecipeCounts
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class RecipeCounts:
    """`RecipeCounts` says how many of a recipe's parameter tuples the formula accepts.

    Attributes:
        n_generated_tuples: The recipe's `n_tuples`, or its number of combinations if it has no `n_tuples`.
        n_valid_tuples: The number of those tuples that the formula accepts.
    """

    n_generated_tuples: int
    n_valid_tuples: int

    def to_json_values(self) -> list[int]:
        """Return the counts as a list of values that JSON can store."""
        return [self.n_generated_tuples, self.n_valid_tuples]

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def compute(cls, formula: Formula, recipe: ParamRecipe) -> Self:
        """Count the recipe's parameter tuples, and those of them that the formula accepts."""
        if recipe.n_tuples is None:
            n_generated_tuples = recipe.n_combinations
        else:
            n_generated_tuples = recipe.n_tuples
        return cls(n_generated_tuples=n_generated_tuples, n_valid_tuples=len(formula.build_param_tuples(recipe)))

    @classmethod
    def from_json_values(cls, values: list[int]) -> Self:
        """Rebuild the counts from `values`, the result of `to_json_values`."""
        n_generated_tuples, n_valid_tuples = values
        return cls(n_generated_tuples=n_generated_tuples, n_valid_tuples=n_valid_tuples)


# ==================================================================================================
#  CandidateOutputs
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class CandidateOutputs:
    """`CandidateOutputs` holds the outputs of 1 candidate test problem.

    Attributes:
        a: The lower bound of the interval.
        b: The upper bound of the interval.
        c_range: The c-range, or the reason why calibration finds none.
        function_values: The function's values at both bounds and at the 3 quarter points between them. At each of
            these x-values, the function is evaluated at ``c = 0`` and then, if there is a c-range, at `c_min` and
            `c_max`. Where the function raises an error, its value is the name of the error's class.
    """

    a: float
    b: float
    c_range: CRange | str
    function_values: tuple[float | str, ...]

    def is_equal_to(self, other: Self) -> bool:
        """Return whether all outputs are equal, where NaN equals NaN, unlike with ``==``."""
        if (self.a, self.b, self.c_range) != (other.a, other.b, other.c_range) or len(self.function_values) != len(
            other.function_values
        ):
            return False
        else:
            return all(map(self._is_same_function_value, self.function_values, other.function_values))

    def changed_function_value_pairs(self, base_outputs: Self) -> list[tuple[float | str, float | str]]:
        """Return the pairs of a base value and a current value that differ, at the points that both versions evaluate.

        If the intervals differ, no points are compared. If only the c-ranges differ, only the points at ``c = 0`` are
        compared.
        """
        if (self.a, self.b) != (base_outputs.a, base_outputs.b):
            return []

        if self.c_range == base_outputs.c_range:
            pairs = zip(base_outputs.function_values, self.function_values, strict=True)
        else:
            pairs = zip(base_outputs.function_values_at_c_0(), self.function_values_at_c_0(), strict=True)
        return [
            (base_value, current_value)
            for base_value, current_value in pairs
            if not self._is_same_function_value(base_value, current_value)
        ]

    def largest_relative_change_of_function_values(self, base_outputs: Self) -> float:
        """Return the largest change of a function value from `base_outputs`, relative to the larger of the 2 values.

        The result is infinite if a finite value changed to an error, NaN or infinity, or the other way around. It is 0
        if no function value changed.
        """
        largest_change = 0.0
        for base_value, current_value in self.changed_function_value_pairs(base_outputs):
            for value in (base_value, current_value):
                if isinstance(value, str) or not math.isfinite(value):
                    return math.inf
            larger_abs_value = max(abs(base_value), abs(current_value))
            # each term is divided on its own, because the difference of 2 large values can overflow
            change = abs(current_value / larger_abs_value - base_value / larger_abs_value)
            largest_change = max(largest_change, change)
        return largest_change

    def function_values_at_c_0(self) -> tuple[float | str, ...]:
        """Return the function's values at ``c = 0``, 1 per x-value."""
        if isinstance(self.c_range, CRange):
            return self.function_values[::3]
        else:
            return self.function_values

    def to_json_values(self) -> list[Any]:
        """Return the outputs as a list of values that JSON can store."""
        if isinstance(self.c_range, CRange):
            c_range = [self.c_range.c_min, self.c_range.c_max]
        else:
            c_range = self.c_range
        return [self.a, self.b, c_range, list(self.function_values)]

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _is_same_function_value(value: float | str, other: float | str) -> bool:
        """Return whether the 2 values are equal, or both NaN."""
        # NaN is the only value that differs from itself
        return value == other or (value != value and other != other)

    @staticmethod
    def _evaluate_function(test_problem: CandidateTestProblem, x: float, c: float) -> float | str:
        """Return the function's value at 1 point, or the name of the error's class if the function raises one."""
        try:
            return float(test_problem.xc_fun(x, c))
        except Exception as error:  # noqa: BLE001 -- a formula can raise any error, and each one is an output too
            return type(error).__name__

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def compute(cls, test_problem: CandidateTestProblem) -> Self:
        """Calibrate the c-range of the test problem, and evaluate its function."""
        a, b = test_problem.a, test_problem.b
        width = b - a
        c_range = c_range_or_rejection_reason(test_problem)
        if isinstance(c_range, CRange):
            c_values = (0.0, c_range.c_min, c_range.c_max)
        else:
            c_values = (0.0,)
        function_values = tuple(
            cls._evaluate_function(test_problem, x, c)
            for x in (a, a + width / 4, a + width / 2, a + 3 * width / 4, b)
            for c in c_values
        )
        return cls(a=a, b=b, c_range=c_range, function_values=function_values)

    @classmethod
    def from_json_values(cls, values: list[Any]) -> Self:
        """Rebuild the outputs from `values`, the result of `to_json_values`."""
        a, b, c_range, function_values = values
        if isinstance(c_range, list):
            c_range = CRange(*c_range)
        return cls(a=a, b=b, c_range=c_range, function_values=tuple(function_values))


# ==================================================================================================
#  FormulaOutputs
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class FormulaOutputs:
    """`FormulaOutputs` holds the outputs of 1 formula: its recipes' counts, and the outputs of each of its candidates.

    Attributes:
        number: The formula's number.
        name: The formula's name.
        counts_per_recipe: The counts of each recipe, in the order of the formula's recipes.
        candidate_outputs: The outputs of each candidate test problem, by its parameter values.
    """

    number: tuple[int, ...]
    name: str
    counts_per_recipe: tuple[RecipeCounts, ...]
    candidate_outputs: Mapping[tuple[float, ...], CandidateOutputs]

    def to_json_values(self) -> dict[str, Any]:
        """Return the outputs as a dictionary that JSON can store."""
        return {
            "number": list(self.number),
            "name": self.name,
            "counts_per_recipe": [counts.to_json_values() for counts in self.counts_per_recipe],
            "candidate_outputs": [
                [list(param_values), outputs.to_json_values()]
                for param_values, outputs in self.candidate_outputs.items()
            ],
        }

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def compute(cls, formula: Formula) -> Self:
        """Compute the formula's outputs, over all of its recipes."""
        return cls(
            number=formula.number,
            name=formula.name,
            counts_per_recipe=tuple(RecipeCounts.compute(formula, recipe) for recipe in formula.recipes()),
            candidate_outputs={
                test_problem.id.param_values: CandidateOutputs.compute(test_problem)
                for test_problem in formula.build_all_candidates()
            },
        )

    @classmethod
    def from_json_values(cls, values: dict[str, Any]) -> Self:
        """Rebuild the outputs from `values`, the result of `to_json_values`."""
        return cls(
            number=tuple(values["number"]),
            name=values["name"],
            counts_per_recipe=tuple(RecipeCounts.from_json_values(counts) for counts in values["counts_per_recipe"]),
            candidate_outputs={
                tuple(param_values): CandidateOutputs.from_json_values(outputs)
                for param_values, outputs in values["candidate_outputs"]
            },
        )


# ==================================================================================================
#  The outputs of several formulas
# ==================================================================================================
def shipped_formulas() -> list[Formula]:
    """Return every formula that the sunnbear package defines."""
    return [formula for formula in FormulaRegistry.formulas() if is_sunnbear_module(type(formula).__module__)]


def compute_formula_outputs(formulas: Iterable[Formula]) -> dict[str, FormulaOutputs]:
    """Compute the outputs of these formulas in worker processes, and return them by stable id.

    This can take long if a recipe with an `n_tuples` has no precomputed tuples, because the library max-div then has to
    pick them, after its functions are compiled.

    Raises:
        ValueError: If a formula has no stable id, by which 2 versions of the formula are matched.
    """
    # --- check the formulas ---------------------
    formulas = list(formulas)
    for formula in formulas:
        if formula.stable_id is None:
            raise ValueError(f"{formula.label} has no stable_id, which the pre-check needs to find its base version.")

    # --- prepare max-div ------------------------
    stored_tuples = PrecomputedParamTuplesStore.load()
    is_max_div_needed = False
    for formula in formulas:
        for recipe in formula.recipes():
            if recipe.n_tuples is not None and stored_tuples.find(formula.stable_id, recipe) is None:
                is_max_div_needed = True
    if is_max_div_needed:
        # compile the functions of max-div once here, so that the worker processes load them from the disk cache
        max_div.numba_precompile()

    # --- compute the outputs --------------------
    with ProcessPoolExecutor() as process_pool:
        outputs = process_pool.map(FormulaOutputs.compute, formulas)
        return dict(zip([formula.stable_id for formula in formulas], outputs, strict=True))


def save_formula_outputs(path: Path, outputs_by_stable_id: Mapping[str, FormulaOutputs]) -> None:
    """Write the outputs of the formulas to a JSON file, from which `load_formula_outputs` reads equal floats."""
    json_values = {stable_id: outputs.to_json_values() for stable_id, outputs in outputs_by_stable_id.items()}
    path.write_text(json.dumps(json_values))


def load_formula_outputs(path: Path) -> dict[str, FormulaOutputs]:
    """Return the outputs in a file of `save_formula_outputs`, by stable id."""
    json_values = json.loads(path.read_text())
    return {stable_id: FormulaOutputs.from_json_values(values) for stable_id, values in json_values.items()}


if __name__ == "__main__":
    main()
