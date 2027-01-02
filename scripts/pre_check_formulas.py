"""Find the formulas that changed since a base version, and run every check on their test problems.

The maintainer runs this script, through ``make pre-check-formulas``, after designing or changing a formula or a recipe,
so that a mistake shows before the benchmark suite pipeline runs over the whole catalog.

**Which formulas changed:** the script computes the outputs of every shipped formula in the base version and in the
checkout, with `scripts/formula_outputs.py`, and compares the 2 (`FormulaChange`).

- A formula counts as changed at any difference, however small. So the script also finds a formula that changed only
  through shared code.
- The functions are compared at a few points per test problem, so the script misses a change that acts only between
  these points. To check all test problems of such a formula, name it with the option ``--formulas``.

**Which test problems are checked:**

- all test problems of a formula, if the 2 versions compute different outputs for a test problem that both contain, or
  if ``--formulas`` names the formula;
- otherwise, only the new ones, because the outputs of the others are the same.

**What is checked** (`check_formula`), with the same functions that the unit tests call at only a few test problems per
formula:

- candidate validation of the benchmark suite pipeline. Its rejections are only counted, because a formula may have a
  few test problems that validation rejects;
- the agreement of the function's values with those computed by mpmath;
- the sign of the function next to its roots, which has to be opposite on the 2 sides of a root;
- the effect of ``c`` that the formula's presentation declares;
- the size of the function's values where the function could return infinity or NaN, such as at a pole;
- the size of the function's values at both bounds, which shows whether the function underflows toward a bound.

The report goes to the console and to ``script_outputs/pre_check/report.txt``. The script exits with status 1 if a check
finds errors. Changed outputs alone never make the script fail, because only the designer can say whether the changes
are intended.

Usage:

    make pre-check-formulas                             # compare with main
    make pre-check-formulas BASE=v0.4.60                # compare with a tag, a branch or a commit
    make pre-check-formulas FORMULAS="2.7.1.4 3.2"      # also check formula 2.7.1.4 and every formula of 3.2

The base version has to contain `scripts/formula_outputs.py`, because each version computes its outputs with its own
code. Both versions run with the checkout's installed packages.
"""

import argparse
import functools
import itertools
import math
import os
import subprocess
import sys
import tarfile
import tempfile
import time
from collections import Counter
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Self

from sunnbear._core.benchmark.suites.pipeline.core import PipelineProgressTracker, PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.stages import CandidateValidationStage
from sunnbear._core.benchmark.suites.pipeline.state import IntervalBounds, PipelineState
from sunnbear._core.problems.core import CandidateTestProblem, Formula, ParamRecipe, ParamTupleValidity, ProblemId
from sunnbear._core.problems.core.param_tuple_building import ParamTupleBuilder
from sunnbear._core.problems.core.values_at_bounds import has_large_enough_abs_values_at_bounds
from sunnbear._core.utils.stdout import use_line_buffered_stdout
from sunnbear._core.utils.worker_pool import WorkerPool
from tests.problems.catalog.spec_collection import (
    collect_finite_values_specs,
    collect_mpmath_comparison_specs,
    collect_sign_change_specs,
)
from tests.problems.helpers.effect_of_c_check import follows_declared_effect_of_c
from tests.problems.helpers.finite_values import FiniteValuesSpec
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.problems.helpers.sign_change import SignChangeSpec

from .formula_outputs import CandidateOutputs, FormulaOutputs, RecipeCounts, load_formula_outputs, shipped_formulas

_ROOT_FOLDER = Path(__file__).resolve().parents[1]
_REPORT_PATH = _ROOT_FOLDER / "script_outputs" / "pre_check" / "report.txt"

# A worker process checks at most this many test problems of 1 formula at a time. With larger batches, a formula with
# slow checks would keep 1 process busy long after the others are done.
_MAX_TEST_PROBLEMS_PER_BATCH = 10

# The report names at most this many test problems per check and formula.
_MAX_REPORTED_ERRORS_PER_CHECK = 10

_MPMATH_CHECK_NAME = "mpmath"
_SIGN_CHECK_NAME = "sign next to a root"
_EFFECT_OF_C_CHECK_NAME = "effect of c"
_FINITE_VALUES_CHECK_NAME = "finite values"
_VALUES_AT_BOUNDS_CHECK_NAME = "values at the bounds"
_CHECK_NAMES = (
    _MPMATH_CHECK_NAME,
    _SIGN_CHECK_NAME,
    _EFFECT_OF_C_CHECK_NAME,
    _FINITE_VALUES_CHECK_NAME,
    _VALUES_AT_BOUNDS_CHECK_NAME,
)

# The guidelines of `FORMULA_DESIGN.md` don't apply to the formulas of this category.
_PUBLISHED_TEST_PROBLEMS_CATEGORY_NUMBER = 1

# Under this key, `FormulaCheckResults.n_per_validation_result` holds the number of test problems that pass validation.
_PASS = "pass"


def main() -> None:
    """Compare the checkout with the base version, check what changed, and write the report."""
    # --- options --------------------------------
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", default="main", help="the version to compare with: a git tag, branch or commit")
    parser.add_argument(
        "--formulas",
        nargs="*",
        default=[],
        type=Formula.parse_number,
        metavar="NUMBER",
        help="the number of a formula or a family, whose test problems are all checked, also if none changed",
    )
    args = parser.parse_args()
    formulas = shipped_formulas()
    stable_ids_given_by_hand = set()
    for number in args.formulas:
        stable_ids = {formula.stable_id for formula in formulas if formula.number[: len(number)] == number}
        if not stable_ids:
            parser.error(f"no formula has a number that is or starts with {Formula.format_number(number)}")
        stable_ids_given_by_hand |= stable_ids
    use_line_buffered_stdout()

    # --- find the changes -----------------------
    t_start = time.perf_counter()
    base_commit = resolve_commit(args.base)
    print(f"Computing the outputs of every formula in {args.base} ({base_commit}) and in the checkout ...")
    base_outputs_by_stable_id, current_outputs_by_stable_id = compute_outputs_of_both_versions(base_commit)
    changes_by_stable_id = {
        change.stable_id: change for change in compare(base_outputs_by_stable_id, current_outputs_by_stable_id)
    }
    print(f"{len(changes_by_stable_id)} formulas differ; found in {time.perf_counter() - t_start:.0f} s.")

    # --- check the test problems ----------------
    t_start = time.perf_counter()
    formulas_to_check = []
    param_values_to_check_by_stable_id = {}
    for formula in formulas:
        change = changes_by_stable_id.get(formula.stable_id)
        is_given_by_hand = formula.stable_id in stable_ids_given_by_hand
        is_new_or_changed = change is not None and change.kind in (FormulaChangeKind.NEW, FormulaChangeKind.CHANGED)
        if is_given_by_hand or is_new_or_changed:
            formulas_to_check.append(formula)
            param_values_to_check_by_stable_id[formula.stable_id] = select_param_values_to_check(
                current_outputs_by_stable_id[formula.stable_id], change, is_given_by_hand=is_given_by_hand
            )
    n_to_check = sum(map(len, param_values_to_check_by_stable_id.values()))
    print(f"Checking {n_to_check:,} test problems of {len(formulas_to_check)} formulas ...")
    results_by_stable_id = check_formulas(formulas_to_check, param_values_to_check_by_stable_id)
    param_tuple_pool_counts_by_stable_id = compute_param_tuple_pool_counts_of_formulas(formulas_to_check)
    print(f"Checked in {time.perf_counter() - t_start:.0f} s.\n")

    # --- write the report -----------------------
    blocks = [
        describe_formula(
            current_outputs_by_stable_id[formula.stable_id],
            changes_by_stable_id.get(formula.stable_id),
            results_by_stable_id[formula.stable_id],
            param_tuple_pool_counts_per_recipe=param_tuple_pool_counts_by_stable_id[formula.stable_id],
            base_commit=base_commit,
        )
        for formula in formulas_to_check
    ]
    table = describe_all_formulas(
        base_outputs_by_stable_id, current_outputs_by_stable_id, changes_by_stable_id, results_by_stable_id
    )
    report = "\n\n".join([f"Pre-check of the formulas, compared with {args.base} ({base_commit})", *blocks, table])
    _REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    _REPORT_PATH.write_text(report + "\n")
    print(report)
    print(f"\nThe report is in {_REPORT_PATH}.")
    n_errors = sum(len(results.errors) for results in results_by_stable_id.values())
    if n_errors > 0:
        sys.exit(f"The checks found {n_errors:,} errors.")


# ==================================================================================================
#  FormulaChange
# ==================================================================================================
class FormulaChangeKind(Enum):
    """`FormulaChangeKind` says how a formula differs from the base version."""

    NEW = "new"
    CHANGED = "changed"
    RENUMBERED = "renumbered"  # only the formula's number or name differs, not what it computes
    REMOVED = "removed"


@dataclass(frozen=True, kw_only=True)
class FormulaChange:
    """`FormulaChange` says how 1 formula differs between the base version and the checkout, matched by its stable id.

    Attributes:
        stable_id: The formula's stable id, which stays the same when its number changes.
        base_outputs: The outputs in the base version, or None for a new formula.
        current_outputs: The outputs in the checkout, or None for a removed formula.
    """

    stable_id: str
    base_outputs: FormulaOutputs | None
    current_outputs: FormulaOutputs | None

    @property
    def kind(self) -> FormulaChangeKind:
        """Return how the formula differs, which is only meaningful if `has_difference` returns True."""
        if self.base_outputs is None:
            return FormulaChangeKind.NEW
        elif self.current_outputs is None:
            return FormulaChangeKind.REMOVED
        elif self._has_changed_outputs():
            return FormulaChangeKind.CHANGED
        else:
            return FormulaChangeKind.RENUMBERED

    def has_difference(self) -> bool:
        """Return whether anything differs, also if that is only the formula's number or name."""
        if self.base_outputs is None or self.current_outputs is None:
            return True
        else:
            is_renumbered = self.base_outputs.number != self.current_outputs.number
            is_renamed = self.base_outputs.name != self.current_outputs.name
            if is_renumbered or is_renamed:
                return True
            else:
                return self._has_changed_outputs()

    def new_param_values(self) -> set[tuple[float, ...]]:
        """Return the parameter values of the test problems that only the checkout has."""
        return self._param_values_of(self.current_outputs) - self._param_values_of(self.base_outputs)

    def removed_param_values(self) -> set[tuple[float, ...]]:
        """Return the parameter values of the test problems that only the base version has."""
        return self._param_values_of(self.base_outputs) - self._param_values_of(self.current_outputs)

    def common_candidate_outputs(self) -> dict[tuple[float, ...], tuple[CandidateOutputs, CandidateOutputs]]:
        """Return the base and the current outputs of each test problem that both versions have, by parameter values."""
        if self.base_outputs is None or self.current_outputs is None:
            return {}
        else:
            return {
                param_values: (self.base_outputs.candidate_outputs[param_values], outputs)
                for param_values, outputs in self.current_outputs.candidate_outputs.items()
                if param_values in self.base_outputs.candidate_outputs
            }

    def changed_param_values(self) -> set[tuple[float, ...]]:
        """Return the parameter values of the test problems that both versions have, and whose outputs differ."""
        return {
            param_values
            for param_values, (base_candidate_outputs, outputs) in self.common_candidate_outputs().items()
            if not outputs.is_equal_to(base_candidate_outputs)
        }

    def largest_relative_change_of_function_values(self) -> float:
        """Return the largest change of a function value between the 2 versions, relative to the larger of the 2 values.

        The result is infinite if a finite value changed to an error, NaN or infinity, or the other way around. It is 0
        if no function value changed.
        """
        return max(
            (
                current_candidate_outputs.largest_relative_change_of_function_values(base_candidate_outputs)
                for base_candidate_outputs, current_candidate_outputs in self.common_candidate_outputs().values()
            ),
            default=0.0,
        )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _has_changed_outputs(self) -> bool:
        """Return whether anything but the number and the name differs, for a formula that both versions have."""
        if self.base_outputs.counts_per_recipe != self.current_outputs.counts_per_recipe or self._param_values_of(
            self.base_outputs
        ) != self._param_values_of(self.current_outputs):
            return True
        else:
            return len(self.changed_param_values()) > 0

    @staticmethod
    def _param_values_of(outputs: FormulaOutputs | None) -> set[tuple[float, ...]]:
        """Return the parameter values of every test problem in `outputs`, and none if the formula is missing."""
        if outputs is None:
            return set()
        else:
            return set(outputs.candidate_outputs)


def compare(
    base_outputs_by_stable_id: Mapping[str, FormulaOutputs], current_outputs_by_stable_id: Mapping[str, FormulaOutputs]
) -> list[FormulaChange]:
    """Return 1 `FormulaChange` per formula that differs between the 2 versions, given their outputs by stable id."""
    changes = [
        FormulaChange(
            stable_id=stable_id,
            base_outputs=base_outputs_by_stable_id.get(stable_id),
            current_outputs=current_outputs_by_stable_id.get(stable_id),
        )
        for stable_id in sorted(base_outputs_by_stable_id.keys() | current_outputs_by_stable_id.keys())
    ]
    return [change for change in changes if change.has_difference()]


def select_param_values_to_check(
    current_outputs: FormulaOutputs, change: FormulaChange | None, *, is_given_by_hand: bool
) -> list[tuple[float, ...]]:
    """Return the parameter values of the formula's test problems to check, in the order of `current_outputs`.

    These are all test problems if `is_given_by_hand` is True, or if the outputs of a test problem that both versions
    have differ. Otherwise, they are only the new ones.

    Args:
        current_outputs: The formula's outputs in the checkout.
        change: How the formula differs from the base version. It may be None, for a formula that doesn't differ, only
            if `is_given_by_hand` is True.
        is_given_by_hand: Whether the option ``--formulas`` names the formula, so that all its test problems are
            checked.
    """
    all_param_values = list(current_outputs.candidate_outputs)
    if is_given_by_hand or change.changed_param_values():
        return all_param_values
    else:
        new_param_values = change.new_param_values()
        return [param_values for param_values in all_param_values if param_values in new_param_values]


# ==================================================================================================
#  FormulaCheckResults
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class FormulaCheckResults:
    """`FormulaCheckResults` holds what the checks found on the checked test problems of 1 formula.

    Attributes:
        n_per_validation_result: The number of test problems per result of candidate validation: `_PASS`, or the reason
            of the rejection.
        n_not_judged_per_check: For each check that can't judge some of the test problems, the number of those test
            problems.
        errors: The name of the check and the test problem, for each test problem that fails a check. If the check
            raises an error, the name of the error's class follows the name of the check.
    """

    n_per_validation_result: Mapping[str, int]
    n_not_judged_per_check: Mapping[str, int]
    errors: tuple[tuple[str, ProblemId], ...]

    @property
    def n_checked(self) -> int:
        """Return the number of checked test problems, each of which has 1 validation result."""
        return sum(self.n_per_validation_result.values())

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def merge(cls, results_per_batch: Iterable[Self]) -> Self:
        """Return the results over all test problems of a formula, from those of its batches."""
        n_per_validation_result, n_not_judged_per_check = Counter(), Counter()
        errors = []
        for results in results_per_batch:
            n_per_validation_result.update(results.n_per_validation_result)
            n_not_judged_per_check.update(results.n_not_judged_per_check)
            errors += results.errors
        return cls(
            n_per_validation_result=n_per_validation_result,
            n_not_judged_per_check=n_not_judged_per_check,
            errors=tuple(errors),
        )


def check_formula(formula: Formula, param_values_to_check: Iterable[tuple[float, ...]]) -> FormulaCheckResults:
    """Run every check on the formula's test problems with these parameter values.

    A check that raises an error counts as failed.
    """
    test_problems = [formula.build_candidate(param_values) for param_values in param_values_to_check]
    checks = _create_checks(formula)
    n_not_judged_per_check = Counter()
    errors = []
    for test_problem in test_problems:
        for check_name, check in checks.items():
            try:
                verdict = check(test_problem)
            except Exception as error:  # noqa: BLE001 -- 1 broken formula must not stop the checks of the others
                errors.append((f"{check_name}, which raised {type(error).__name__}", test_problem.id))
            else:
                if verdict is None:
                    n_not_judged_per_check[check_name] += 1
                elif not verdict:
                    errors.append((check_name, test_problem.id))
    return FormulaCheckResults(
        n_per_validation_result=_count_validation_results(test_problems),
        n_not_judged_per_check=n_not_judged_per_check,
        errors=tuple(errors),
    )


def check_formulas(
    formulas: Iterable[Formula], param_values_to_check_by_stable_id: Mapping[str, Sequence[tuple[float, ...]]]
) -> dict[str, FormulaCheckResults]:
    """Run `check_formula` on all formulas in worker processes, which share the work of each formula.

    Args:
        formulas: The formulas to check.
        param_values_to_check_by_stable_id: For each formula, by stable id, the parameter values of its test
            problems to check.

    Returns:
        The results by stable id.
    """
    formula_batch_pairs = [
        (formula, batch)
        for formula in formulas
        for batch in itertools.batched(
            param_values_to_check_by_stable_id[formula.stable_id], _MAX_TEST_PROBLEMS_PER_BATCH
        )
    ]
    batch_results_by_stable_id = {formula.stable_id: [] for formula in formulas}
    if formula_batch_pairs:
        n_batches = len(formula_batch_pairs)
        with ProcessPoolExecutor() as process_pool:
            results = process_pool.map(check_formula, *zip(*formula_batch_pairs, strict=True))
            for i_batch, ((formula, _), batch_results) in enumerate(zip(formula_batch_pairs, results, strict=True)):
                batch_results_by_stable_id[formula.stable_id].append(batch_results)
                # print a line each time that another 10% is done
                percentage_done = 100 * (i_batch + 1) // n_batches
                if percentage_done // 10 > 100 * i_batch // n_batches // 10:
                    print(f"  {percentage_done}% done")
    return {stable_id: FormulaCheckResults.merge(results) for stable_id, results in batch_results_by_stable_id.items()}


def _create_checks(formula: Formula) -> dict[str, Callable[[CandidateTestProblem], bool | None]]:
    """Return the checks of 1 test problem of this formula, by their names in the report.

    Each check returns whether the test problem passes, or None if the check can't judge it.
    """
    mpmath_spec = next(
        (spec for spec in collect_mpmath_comparison_specs() if spec.formula_number == formula.number), None
    )
    sign_change_spec = next(
        (spec for spec in collect_sign_change_specs() if spec.formula_number == formula.number), None
    )
    finite_values_spec = next(
        (spec for spec in collect_finite_values_specs() if spec.formula_number == formula.number), None
    )
    return {
        _MPMATH_CHECK_NAME: functools.partial(_agrees_with_mpmath, mpmath_spec=mpmath_spec),
        _SIGN_CHECK_NAME: functools.partial(_has_expected_signs_next_to_roots, sign_change_spec=sign_change_spec),
        _EFFECT_OF_C_CHECK_NAME: follows_declared_effect_of_c,
        _FINITE_VALUES_CHECK_NAME: functools.partial(
            _is_finite_where_it_could_fail, finite_values_spec=finite_values_spec
        ),
        _VALUES_AT_BOUNDS_CHECK_NAME: _has_large_enough_abs_values_at_bounds,
    }


def _agrees_with_mpmath(test_problem: CandidateTestProblem, *, mpmath_spec: MpmathComparisonSpec | None) -> bool | None:
    """Return whether the formula agrees with mpmath, or None if mpmath gives no value to compare with."""
    if mpmath_spec is None:
        return None
    mpmath_values = mpmath_spec.compute_mpmath_values(test_problem)
    if all(mpmath_value.value is None for mpmath_value in mpmath_values):
        return None
    else:
        return mpmath_spec.find_disagreements(test_problem, mpmath_values) == []


def _has_expected_signs_next_to_roots(
    test_problem: CandidateTestProblem, *, sign_change_spec: SignChangeSpec | None
) -> bool | None:
    """Return whether the signs next to the roots are as expected, or None if no spec checks this test problem."""
    if sign_change_spec is None or not sign_change_spec.is_checked(test_problem):
        return None
    else:
        return sign_change_spec.find_sign_errors(test_problem) == []


def _is_finite_where_it_could_fail(
    test_problem: CandidateTestProblem, *, finite_values_spec: FiniteValuesSpec | None
) -> bool | None:
    """Return whether ``abs(f)`` is within the limit at each pair ``(x, c)`` of the spec, or None without a spec."""
    if finite_values_spec is None:
        return None
    else:
        return finite_values_spec.find_values_beyond_limit(test_problem) == []


def _has_large_enough_abs_values_at_bounds(test_problem: CandidateTestProblem) -> bool | None:
    """Return whether the function does not underflow at a bound, or None for a formula of category 1.

    Category 1 reproduces published test problems as they are, and some of these have a root at a bound.
    """
    if test_problem.formula.number[0] == _PUBLISHED_TEST_PROBLEMS_CATEGORY_NUMBER:
        return None
    else:
        return has_large_enough_abs_values_at_bounds(test_problem.xc_fun, test_problem.a, test_problem.b)


def _count_validation_results(test_problems: Iterable[CandidateTestProblem]) -> Counter[str]:
    """Run the pipeline's candidate validation on the test problems, and count them per result."""
    state = PipelineState()
    interval_bounds = {problem.id: IntervalBounds(a=problem.a, b=problem.b) for problem in test_problems}
    state.create_state_accessor(PipelineStageId.CANDIDATE_GENERATION).add_candidates(interval_bounds)
    state.finish_stage(PipelineStageId.CANDIDATE_GENERATION)
    state.run_stage(
        CandidateValidationStage(), worker_pool=WorkerPool(n_workers=1), progress_tracker=PipelineProgressTracker()
    )
    counts = Counter()
    for problem_id in interval_bounds:
        drop = state.drop_of(problem_id)
        if drop is None:
            counts[_PASS] += 1
        else:
            counts[drop.reason] += 1
    return counts


# ==================================================================================================
#  The pools of the recipes with an `n_tuples`
# ==================================================================================================
def compute_param_tuple_pool_counts_of_formulas(
    formulas: Collection[Formula],
) -> dict[str, tuple[RecipeCounts | None, ...]]:
    """Run `compute_param_tuple_pool_counts` on each formula, in worker processes; return the results by stable id."""
    with ProcessPoolExecutor() as process_pool:
        param_tuple_pool_counts = process_pool.map(compute_param_tuple_pool_counts, formulas)
        return dict(zip([formula.stable_id for formula in formulas], param_tuple_pool_counts, strict=True))


def compute_param_tuple_pool_counts(formula: Formula) -> tuple[RecipeCounts | None, ...]:
    """Count the visited and the valid combinations for the pool of each recipe with an `n_tuples`.

    For such a recipe, `ParamTupleBuilder` visits the combinations of the recipe's values 1 by 1, and collects the valid
    ones in a pool (`ParamTuplePool`), from which max-div picks the `n_tuples` tuples.

    The recipe's own counts cover only the picked tuples, which are all valid, so they don't show how many combinations
    the formula rejects. The counts of the visited combinations show that.

    Returns:
        One item per recipe, which is None for a recipe without an `n_tuples`. In the other items, `n_generated_tuples`
        is the number of visited combinations, and `n_valid_tuples` the number of valid ones among them.
    """
    return tuple(
        None if recipe.n_tuples is None else _count_visited_combinations(formula, recipe)
        for recipe in formula.recipes()
    )


def _count_visited_combinations(formula: Formula, recipe: ParamRecipe) -> RecipeCounts:
    """Build the pool of this recipe, and count the combinations that were visited for it and those that are valid."""
    n_visited = 0

    def check_validity_and_count(*combination: float) -> ParamTupleValidity:
        """Return the validity of a combination, and add 1 to `n_visited`."""
        nonlocal n_visited
        # each visited combination is checked once, so the number of calls is the number of visited combinations
        n_visited += 1
        return formula.check_param_tuple_validity(*combination)

    param_tuple_pool = ParamTupleBuilder(check_validity=check_validity_and_count).build_pool(recipe)
    return RecipeCounts(n_generated_tuples=n_visited, n_valid_tuples=len(param_tuple_pool.combination_indices))


# ==================================================================================================
#  The 2 versions
# ==================================================================================================
def resolve_commit(base_version: str) -> str:
    """Return the short hash of the commit that `base_version` names.

    Raises:
        SystemExit: If git knows no such commit.
    """
    result = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", "--short=8", f"{base_version}^{{commit}}"],
        cwd=_ROOT_FOLDER,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        sys.exit(f"git knows no tag, branch or commit {base_version!r}.")
    else:
        return result.stdout.strip()


def compute_outputs_of_both_versions(base_commit: str) -> tuple[dict[str, FormulaOutputs], dict[str, FormulaOutputs]]:
    """Return the outputs of every formula in the base version and in the checkout, by stable id.

    The files of the base version are written to a temporary folder, so that no branch switch or worktree is needed.

    Raises:
        SystemExit: If the base version doesn't contain `scripts/formula_outputs.py`.
    """
    with tempfile.TemporaryDirectory() as temporary_folder:
        # --- unpack the base version ------------
        archive_path = Path(temporary_folder) / "base.tar"
        subprocess.run(["git", "archive", f"--output={archive_path}", base_commit], cwd=_ROOT_FOLDER, check=True)
        base_folder = Path(temporary_folder) / "base"
        with tarfile.open(archive_path) as archive:
            archive.extractall(base_folder, filter="data")
        if not (base_folder / "scripts" / "formula_outputs.py").exists():
            sys.exit(f"{base_commit} can't be the base version, because it has no scripts/formula_outputs.py.")

        # --- compute the outputs ----------------
        outputs_per_version = []
        for version_folder in (base_folder, _ROOT_FOLDER):
            path = Path(temporary_folder) / "formula_outputs.json"
            subprocess.run(
                [sys.executable, "-m", "scripts.formula_outputs", str(path)],
                cwd=version_folder,
                # Python searches `src` before the installed packages, so `import sunnbear` imports this version
                env={**os.environ, "PYTHONPATH": str(version_folder / "src")},
                check=True,
            )
            outputs_per_version.append(load_formula_outputs(path))
    base_outputs_by_stable_id, current_outputs_by_stable_id = outputs_per_version
    return base_outputs_by_stable_id, current_outputs_by_stable_id


# ==================================================================================================
#  The report
# ==================================================================================================
def describe_formula(
    current_outputs: FormulaOutputs,
    change: FormulaChange | None,
    results: FormulaCheckResults,
    *,
    param_tuple_pool_counts_per_recipe: Sequence[RecipeCounts | None],
    base_commit: str,
) -> str:
    """Return the report's block of 1 formula: how it differs from the base version, and what the checks found.

    Args:
        current_outputs: The formula's outputs in the checkout.
        change: How the formula differs from the base version, or None if it doesn't.
        results: What the checks found.
        param_tuple_pool_counts_per_recipe: The result of `compute_param_tuple_pool_counts`.
        base_commit: The short hash of the base version's commit.
    """
    if change is None:
        base_outputs = current_outputs
    else:
        base_outputs = change.base_outputs
    title = f"f{Formula.format_number(current_outputs.number)}  {current_outputs.name}"
    lines_per_label = {
        "changed": _describe_change(change),
        "recipes": _describe_recipes(current_outputs, base_outputs, param_tuple_pool_counts_per_recipe),
        **_describe_check_results(results, n_test_problems=len(current_outputs.candidate_outputs)),
    }
    lines = [f"{title:<72}base: {base_commit}"]
    for label, label_lines in lines_per_label.items():
        for i_line, line in enumerate(label_lines):
            if i_line == 0:
                prefix = f"{label}:"
            else:
                prefix = ""
            lines.append(f"  {prefix:<13}{line}".rstrip())
    return "\n".join(lines)


def _describe_change(change: FormulaChange | None) -> list[str]:
    """Return the lines on how the formula differs from the base version."""
    if change is None:
        return ["nothing"]
    if change.kind is FormulaChangeKind.NEW:
        return ["new formula"]

    base_outputs, current_outputs = change.base_outputs, change.current_outputs
    lines = []
    if (base_outputs.number, base_outputs.name) != (current_outputs.number, current_outputs.name):
        lines.append(f"number or name, from f{Formula.format_number(base_outputs.number)}  {base_outputs.name}")

    # --- test problems in both versions ---------
    pairs = change.common_candidate_outputs().values()
    of_common = f"of {len(pairs):,} test problems"
    n_with_changed_function_values = sum(
        len(current_candidate_outputs.changed_function_value_pairs(base_candidate_outputs)) > 0
        for base_candidate_outputs, current_candidate_outputs in pairs
    )
    if n_with_changed_function_values > 0:
        largest_change = change.largest_relative_change_of_function_values()
        if math.isinf(largest_change):
            size = "some of them to or from an error, NaN or infinity"
        else:
            size = f"by a relative {largest_change:.1e} at most"
        lines.append(f"function values of {n_with_changed_function_values:,} {of_common}, {size}")
    n_with_changed_interval = sum(
        (base_candidate_outputs.a, base_candidate_outputs.b)
        != (current_candidate_outputs.a, current_candidate_outputs.b)
        for base_candidate_outputs, current_candidate_outputs in pairs
    )
    if n_with_changed_interval > 0:
        lines.append(f"interval of {n_with_changed_interval:,} {of_common}")
    n_with_changed_c_range = sum(
        base_candidate_outputs.c_range != current_candidate_outputs.c_range
        for base_candidate_outputs, current_candidate_outputs in pairs
    )
    if n_with_changed_c_range > 0:
        lines.append(f"c-range of {n_with_changed_c_range:,} {of_common}")

    # --- other test problems --------------------
    n_new, n_removed = len(change.new_param_values()), len(change.removed_param_values())
    if n_new > 0 or n_removed > 0:
        lines.append(f"{n_new:,} new test problems, {n_removed:,} removed")
    if lines:
        return lines
    else:
        return ["only the counts of its recipes"]


def _describe_recipes(
    current_outputs: FormulaOutputs,
    base_outputs: FormulaOutputs | None,
    param_tuple_pool_counts_per_recipe: Sequence[RecipeCounts | None],
) -> list[str]:
    """Return the lines with the counts per recipe, and those of the base version where they differ."""
    # --- 1 line per recipe ----------------------
    if base_outputs is None:
        base_counts_per_recipe = ()
    else:
        base_counts_per_recipe = base_outputs.counts_per_recipe
    lines = ["recipe    tuples   valid   rejected by conditions"]
    for i_recipe, (counts, base_counts, param_tuple_pool_counts) in enumerate(
        itertools.zip_longest(
            current_outputs.counts_per_recipe, base_counts_per_recipe, param_tuple_pool_counts_per_recipe
        ),
        start=1,
    ):
        if counts is None:
            line = f"{i_recipe:>6}   removed"
        else:
            numbers = f"{counts.n_generated_tuples:>10,}{counts.n_valid_tuples:>8,}"
            line = f"{i_recipe:>6}{numbers}   {_describe_rejected_tuples(counts)}"
        remarks = []
        if base_outputs is not None and base_counts is None:
            remarks.append("base: none")
        elif base_counts is not None and base_counts != counts:
            remarks.append(f"base: {base_counts.n_generated_tuples:,} tuples, {base_counts.n_valid_tuples:,} valid")
        if param_tuple_pool_counts is not None:
            share = param_tuple_pool_counts.n_valid_tuples / param_tuple_pool_counts.n_generated_tuples
            remarks.append(
                f"pool: {share:.0%} of {param_tuple_pool_counts.n_generated_tuples:,} visited combinations valid"
            )
        lines.append(f"{line:<46}{'; '.join(remarks)}")

    # --- totals ---------------------------------
    totals = _describe_totals(current_outputs)
    if base_outputs is None:
        lines.append(totals)
    elif _describe_totals(base_outputs) == totals:
        lines.append(f"{totals:<57}base: the same")
    else:
        lines.append(totals)
        lines.append(f"base: {_describe_totals(base_outputs)}")
    return lines


def _describe_rejected_tuples(counts: RecipeCounts) -> str:
    """Return the number of rejected tuples, and their percentage if there are any."""
    n_rejected = counts.n_generated_tuples - counts.n_valid_tuples
    if n_rejected == 0:
        return f"{n_rejected:>3}"
    else:
        return f"{n_rejected:>3,}   ({n_rejected / counts.n_generated_tuples:>3.0%})"


def _describe_totals(outputs: FormulaOutputs) -> str:
    """Return the numbers of valid tuples, near-duplicates and test problems over all recipes of the formula."""
    n_test_problems = len(outputs.candidate_outputs)
    if outputs.counts_per_recipe:
        n_valid_tuples = sum(counts.n_valid_tuples for counts in outputs.counts_per_recipe)
        # of several near-duplicate tuples, `Formula.build_all_candidates` keeps only 1, so the others give no test
        # problem
        n_near_duplicates = n_valid_tuples - n_test_problems
        if n_near_duplicates == 1:
            near_duplicates = "1 near-duplicate"
        else:
            near_duplicates = f"{n_near_duplicates:,} near-duplicates"
        return f"{n_valid_tuples:,} valid tuples, {near_duplicates}, {n_test_problems:,} test problems"
    else:
        return f"no parameters, {n_test_problems} test problem"


def _describe_check_results(results: FormulaCheckResults, *, n_test_problems: int) -> dict[str, list[str]]:
    """Return the lines on the checks, by their label."""
    # --- what was checked -----------------------
    n_checked = results.n_checked
    if n_checked == 0:
        return {"checked": ["nothing, because there are no new or changed test problems"]}

    if n_checked == n_test_problems:
        checked = f"all {n_test_problems:,} test problems"
    else:
        checked = f"only the new ones, {n_checked:,} of {n_test_problems:,} test problems"

    # --- validation -----------------------------
    n_rejected_per_reason = Counter(results.n_per_validation_result)
    n_passed = n_rejected_per_reason.pop(_PASS, 0)
    validation_lines = [f"{n_passed:,} of {n_checked:,} pass"]
    validation_lines += [f"{n:>4,}  {reason}" for reason, n in n_rejected_per_reason.most_common()]

    # --- the other checks -----------------------
    lines_per_label = {"checked": [checked], "validation": validation_lines}
    if results.n_not_judged_per_check:
        lines_per_label["not judged"] = [
            f"{n:>4,}  {check_name}" for check_name, n in results.n_not_judged_per_check.items()
        ]
    problem_ids_per_check = {}
    for check_name, problem_id in results.errors:
        problem_ids_per_check.setdefault(check_name, []).append(problem_id)
    if problem_ids_per_check:
        error_lines = [f"{len(results.errors):,}"]
        for check_name, problem_ids in problem_ids_per_check.items():
            error_lines.append(f"{len(problem_ids):>4,}  {check_name}:")
            error_lines += [f"        {problem_id}" for problem_id in problem_ids[:_MAX_REPORTED_ERRORS_PER_CHECK]]
            if len(problem_ids) > _MAX_REPORTED_ERRORS_PER_CHECK:
                error_lines.append(f"        and {len(problem_ids) - _MAX_REPORTED_ERRORS_PER_CHECK:,} more")
    else:
        # a check that could judge none of the test problems is left out, because listing it would suggest that
        # they passed it
        checks_that_judged = [
            check_name for check_name in _CHECK_NAMES if results.n_not_judged_per_check.get(check_name, 0) < n_checked
        ]
        error_lines = [f"none   ({', '.join(checks_that_judged) or 'no check could judge a test problem'})"]
    lines_per_label["errors"] = error_lines
    return lines_per_label


def describe_all_formulas(
    base_outputs_by_stable_id: Mapping[str, FormulaOutputs],
    current_outputs_by_stable_id: Mapping[str, FormulaOutputs],
    changes_by_stable_id: Mapping[str, FormulaChange],
    results_by_stable_id: Mapping[str, FormulaCheckResults],
) -> str:
    """Return the report's closing table: 1 row per formula that differs or was checked, and the sums per category.

    The sums cover all formulas, also those without a row.
    """
    rows = []
    counts_by_category = {}
    for stable_id in base_outputs_by_stable_id.keys() | current_outputs_by_stable_id.keys():
        # --- the counts of 1 formula ------------
        base_outputs = base_outputs_by_stable_id.get(stable_id)
        current_outputs = current_outputs_by_stable_id.get(stable_id)
        change, results = changes_by_stable_id.get(stable_id), results_by_stable_id.get(stable_id)
        outputs = current_outputs or base_outputs
        n_new = n_removed = n_checked = n_errors = 0
        kind = "unchanged"
        if change is not None:
            n_new, n_removed = len(change.new_param_values()), len(change.removed_param_values())
            kind = change.kind.value
            if base_outputs is not None and base_outputs.number != outputs.number:
                kind += f", was f{Formula.format_number(base_outputs.number)}"
            elif change.kind is FormulaChangeKind.RENUMBERED:
                # only the name of this formula differs
                kind = "renamed"
        if results is not None:
            n_checked, n_errors = results.n_checked, len(results.errors)
        n_before, n_after = (
            0 if version_outputs is None else len(version_outputs.candidate_outputs)
            for version_outputs in (base_outputs, current_outputs)
        )
        counts = (n_before, n_after, n_new, n_removed, n_checked, n_errors)

        # --- its row and the sums ---------------
        if change is not None or results is not None:
            rows.append((outputs.number, outputs.name, kind, counts))
        # a removed formula counts for its category in the base version
        counts_by_category.setdefault(outputs.number[0], []).append(counts)

    def format_row(formula: str, name: str, kind: str, cells: Iterable[int | str]) -> str:
        """Return 1 line of the table."""
        columns = "".join(f"{cell:>10,}" if isinstance(cell, int) else f"{cell:>10}" for cell in cells)
        return f"{formula:<13}{name:<42}{kind:<22}{columns}"

    header = format_row("formula", "name", "change", ("before", "after", "new", "removed", "checked", "errors"))
    lines = [header, "-" * len(header)]
    lines += [
        format_row(f"f{Formula.format_number(number)}", name, kind, counts)
        for number, name, kind, counts in sorted(rows)
    ]
    lines.append("-" * len(header))
    lines += [
        format_row(
            "sum",
            f"all {len(counts_per_formula):,} formulas of category {category}",
            "",
            map(sum, zip(*counts_per_formula, strict=True)),
        )
        for category, counts_per_formula in sorted(counts_by_category.items())
    ]
    all_counts = list(itertools.chain.from_iterable(counts_by_category.values()))
    lines.append(format_row("sum", f"all {len(all_counts):,} formulas", "", map(sum, zip(*all_counts, strict=True))))
    return "\n".join(lines)


if __name__ == "__main__":
    main()
