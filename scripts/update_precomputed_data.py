"""Update the precomputed data of the shipped formulas, so that neither users nor the tests compute it again.

The maintainer runs this script, through ``make precomputed-data``, after changing a recipe, adding a formula, or
changing how the tests compare a formula with mpmath, and then commits the changed files. A test fails when a file is
stale, except after a change that the tests cannot detect; the option ``--recompute-all`` below lists those changes.

The script updates 3 kinds of data, in this order:

- **the parameter tuples of every `ParamSubsetGrid`**, in the file `PRECOMPUTED_PARAM_GRID_SUBSETS_PATH`. A
  `ParamSubsetGrid` is a recipe whose parameter tuples are an evenly spread subset of a grid, which the library max-div
  picks;
- **the fixed test problems**, at which the tests evaluate each formula, in `fixed_test_problems.csv`;
- **mpmath's values of the formulas** at their fixed test problems, in 1 file `precomputed_mpmath_values.json` per
  family of formulas. A test compares the formulas with these values.

The script computes only the data that is missing, and mpmath's values that are stale. It removes the parameter tuples
and mpmath's values that no formula uses anymore, but not the fixed test problems of a removed formula: the maintainer
deletes those rows by hand.

The script computes more with either of these options:

- **``--recompute-all``** computes all parameter tuples and all of mpmath's values again, which takes a few minutes. The
  option is needed after a change that neither the script nor the tests can detect from the files:

  - a change to how max-div selects the tuples, such as another number of iterations, or another version of max-div;
  - a change to a helper or a constant that the tests' mpmath version of a formula uses, such as the number of digits;
  - a change to the c-range of a fixed test problem, because mpmath's values are computed at the ends of the c-range;
  - a change to the smallest `xtol` of the benchmark, because mpmath's values are also computed at that distance from
    each x-value;
  - another version of mpmath.

  The option can also change the tuples of an unchanged recipe, because max-div can pick slightly different ones on
  another platform. It leaves the fixed test problems as they are, because the tests can use them as long as the
  formulas accept their parameter values.

- **The number of a formula** makes the script pick that formula's fixed test problems again. Picking them again is
  needed after a change to the formula's parameters or to the conditions on them.

Usage:

    make precomputed-data
    make precomputed-data RECOMPUTE_ALL=1
    uv run python -m scripts.update_precomputed_data 2.7.4.1    # also pick new fixed test problems for formula 2.7.4.1

Run it as a module, with `-m`: as a file, it can't import from `tests/`.
"""

import argparse
from collections.abc import Collection, Iterable, Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import max_div

from sunnbear._core.problems.catalog import PRECOMPUTED_PARAM_GRID_SUBSETS_PATH
from sunnbear._core.problems.core import CandidateTestProblem, Formula, FormulaRegistry, ParamSubsetGrid
from sunnbear._core.problems.core.params import (
    PrecomputedParamGridSubset,
    load_precomputed_param_grid_subsets,
    write_precomputed_param_grid_subsets,
)
from sunnbear._core.utils.class_origin import is_sunnbear_module
from tests.problems.catalog.spec_collection import collect_mpmath_comparison_specs
from tests.problems.helpers.fixed_test_problems import (
    load_fixed_test_problems,
    stable_ids_with_fixed_test_problems,
    write_fixed_test_problems,
)
from tests.problems.helpers.precomputed_mpmath_values import (
    PrecomputedMpmathValues,
    load_precomputed_mpmath_values,
    write_precomputed_mpmath_values,
)

_QUANTILE_LEVELS = (0.0, 0.25, 0.5, 0.75, 1.0)


def main() -> None:
    """Update the precomputed data of the shipped formulas, and print what changed."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "formula_numbers",
        nargs="*",
        type=Formula.parse_number,
        metavar="formula_number",
        help="the number of a formula whose fixed test problems are picked again",
    )
    parser.add_argument(
        "--recompute-all",
        action="store_true",
        dest="needs_recompute_all",
        help="compute all parameter tuples and all of mpmath's values, also those that are up to date",
    )
    args = parser.parse_args()
    shipped_formulas = [
        formula for formula in FormulaRegistry.formulas() if is_sunnbear_module(type(formula).__module__)
    ]
    shipped_subset_grids = [
        recipe for formula in shipped_formulas for recipe in formula.recipes() if isinstance(recipe, ParamSubsetGrid)
    ]
    update_precomputed_param_grid_subsets(
        PRECOMPUTED_PARAM_GRID_SUBSETS_PATH, shipped_subset_grids, needs_recompute_all=args.needs_recompute_all
    )
    update_fixed_test_problems(shipped_formulas, formula_numbers_to_pick_again=args.formula_numbers)
    update_precomputed_mpmath_values(needs_recompute_all=args.needs_recompute_all)


# ==================================================================================================
#  The parameter tuples of the subset grids
# ==================================================================================================
def update_precomputed_param_grid_subsets(
    path: Path, subset_grids: Iterable[ParamSubsetGrid], *, needs_recompute_all: bool
) -> None:
    """Store exactly the tuples of these subset grids in the file, and print how many subsets were picked and removed.

    Args:
        path: The file to update, which may not exist yet.
        subset_grids: The recipes whose tuples the file holds after the update.
        needs_recompute_all: Whether max-div picks the tuples of every recipe, also where the file already holds them.
    """
    # --- find what to compute -------------------
    # recipes with the same spec share 1 entry
    subset_grids_by_spec = {subset_grid.subset_spec: subset_grid for subset_grid in subset_grids}
    if path.exists():
        old_subsets_by_spec = {subset.subset_spec: subset for subset in load_precomputed_param_grid_subsets(path)}
    else:
        old_subsets_by_spec = {}
    subset_grids_to_compute = [
        subset_grid
        for spec, subset_grid in subset_grids_by_spec.items()
        if needs_recompute_all or spec not in old_subsets_by_spec
    ]

    # --- pick the tuples ------------------------
    picked_subsets = []
    if subset_grids_to_compute:
        # compile the functions of max-div once here, so that the processes of the pool load them from the disk cache
        max_div.numba_precompile()
        with ProcessPoolExecutor() as pool:
            for subset_grid, tuple_indices in zip(
                subset_grids_to_compute,
                pool.map(ParamSubsetGrid.pick_tuple_indices, subset_grids_to_compute),
                strict=True,
            ):
                picked_subsets.append(PrecomputedParamGridSubset(axes=subset_grid.axes, tuple_indices=tuple_indices))

    # --- write the file -------------------------
    subsets_by_spec = {spec: subset for spec, subset in old_subsets_by_spec.items() if spec in subset_grids_by_spec}
    subsets_by_spec |= {subset.subset_spec: subset for subset in picked_subsets}
    write_precomputed_param_grid_subsets(path, subsets_by_spec.values())
    print(
        f"{path.name}: {len(subsets_by_spec)} subsets, {len(picked_subsets)} of them picked now; "
        f"{len(old_subsets_by_spec.keys() - subset_grids_by_spec.keys())} removed"
    )


# ==================================================================================================
#  The fixed test problems
# ==================================================================================================
def update_fixed_test_problems(
    formulas: Iterable[Formula], *, formula_numbers_to_pick_again: Collection[tuple[int, ...]]
) -> None:
    """Pick and write fixed test problems for the formulas that have none, and for those with the given numbers."""
    stable_ids_in_file = stable_ids_with_fixed_test_problems()
    picked_test_problems = []
    for formula in formulas:
        if formula.number in formula_numbers_to_pick_again or formula.stable_id not in stable_ids_in_file:
            test_problems_of_formula = pick_test_problems(formula.build_all_candidates())
            print(f"{formula.label}: picked {len(test_problems_of_formula)} fixed test problems")
            picked_test_problems += test_problems_of_formula
    write_fixed_test_problems(picked_test_problems)


def pick_test_problems(candidates: Sequence[CandidateTestProblem]) -> list[CandidateTestProblem]:
    """Return candidates that together reach the quantiles of each parameter's distinct values at `_QUANTILE_LEVELS`.

    A formula can have an error that depends on only 1 parameter. If that error occurs at adjacent values that cover at
    least 25% of the parameter's sorted distinct values, at least 1 of the picked candidates shows the error.

    If no parameter has more than 1 value, the result is the first candidate.
    """
    unreached_values: set[tuple[int, float]] = set()
    for i_param, values_of_param in enumerate(zip(*(c.id.param_values for c in candidates), strict=True)):
        values = sorted(set(values_of_param))
        # a parameter with 1 value adds nothing, because every candidate reaches that value
        if len(values) > 1:
            unreached_values |= {(i_param, values[round(level * (len(values) - 1))]) for level in _QUANTILE_LEVELS}

    picked_test_problems = []
    # greedy search: each pass picks the candidate that has the most unreached values, and on a tie the first one
    while unreached_values:
        best = max(candidates, key=lambda c: len(unreached_values.intersection(enumerate(c.id.param_values))))
        picked_test_problems.append(best)
        unreached_values -= set(enumerate(best.id.param_values))
    if picked_test_problems:
        return picked_test_problems
    else:
        return [candidates[0]]


# ==================================================================================================
#  mpmath's values
# ==================================================================================================
def update_precomputed_mpmath_values(*, needs_recompute_all: bool) -> None:
    """Store mpmath's values of every formula that has an `MpmathComparisonSpec`, and remove those of other formulas.

    Args:
        needs_recompute_all: Whether mpmath computes the values of every formula, also where they are up to date.
    """
    # --- find what to compute -------------------
    old_values_by_stable_id = load_precomputed_mpmath_values()
    values_by_stable_id = {}
    formula_numbers_to_compute = []
    for spec in collect_mpmath_comparison_specs():
        formula = FormulaRegistry.formula_from_number(spec.formula_number)
        old_values = old_values_by_stable_id.get(formula.stable_id)
        # `_compute_mpmath_values_of_formula` validates the test problems of each formula whose values are computed
        test_problems = load_fixed_test_problems(formula, needs_validation=False)
        if needs_recompute_all or old_values is None or old_values.is_stale(spec, test_problems):
            formula_numbers_to_compute.append(spec.formula_number)
        else:
            values_by_stable_id[formula.stable_id] = old_values

    # --- compute the values ---------------------
    if formula_numbers_to_compute:
        with ProcessPoolExecutor() as pool:
            values_by_stable_id |= dict(pool.map(_compute_mpmath_values_of_formula, formula_numbers_to_compute))

    # --- write the files ------------------------
    write_precomputed_mpmath_values(values_by_stable_id)
    print(
        f"mpmath's values: {len(values_by_stable_id)} formulas, {len(formula_numbers_to_compute)} computed now; "
        f"{len(old_values_by_stable_id.keys() - values_by_stable_id.keys())} removed"
    )


def _compute_mpmath_values_of_formula(formula_number: tuple[int, ...]) -> tuple[str, PrecomputedMpmathValues]:
    """Return the formula's stable id and mpmath's values at its fixed test problems.

    The function takes the formula's number, not its `MpmathComparisonSpec`, because a spec holds functions that cannot
    be sent to another process.
    """
    spec = next(spec for spec in collect_mpmath_comparison_specs() if spec.formula_number == formula_number)
    formula = FormulaRegistry.formula_from_number(formula_number)
    return formula.stable_id, PrecomputedMpmathValues.compute(spec, load_fixed_test_problems(formula))


if __name__ == "__main__":
    main()
