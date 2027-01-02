"""Update the precomputed data of the shipped formulas, so that neither users nor the tests compute it again.

The maintainer runs this script, through ``make precomputed-data``, after changing a recipe, adding a formula, or
changing how the tests compare a formula with mpmath, and then commits the changed files. A test fails when a file is
stale, with 2 exceptions:

- **A change to the conditions on a formula's parameters, or to how `ParamTuplePool` finds the valid combinations,**
  after which the library max-div picks the parameter tuples from other combinations. This script detects such a change,
  and so do the release script and a test that runs only with pytest's option ``--include-slow-tests``.
- **The changes that the option ``--recompute-all`` below lists,** after which no test fails, and this script doesn't
  compute the data again by itself.

The script updates 3 kinds of data, in this order:

- **the parameter tuples of every recipe with an `n_tuples`**, in the data artifact `precomputed_param_tuples`. The
  tuples of such a recipe are an evenly spread subset of its valid combinations, which max-div picks;
- **the fixed test problems**, at which the tests evaluate each formula, in `fixed_test_problems.csv`;
- **mpmath's values of the formulas** at their fixed test problems, in 1 file `precomputed_mpmath_values.json` per
  family of formulas. A test compares the formulas with these values.

The script computes only the data that is missing, and the parameter tuples and mpmath's values that are stale. To find
stale parameter tuples, it looks for the valid combinations of each recipe again; the docstring of `find_stale_recipes`
says how long that takes.

The script removes the parameter tuples and mpmath's values that no formula uses anymore, but not the fixed test
problems of a removed formula: the maintainer deletes those rows by hand.

The script computes more with either of these options:

- **``--recompute-all``** computes all parameter tuples and all of mpmath's values again, which takes a few minutes. The
  option is needed after a change that makes stored data stale, if no test fails and the script doesn't compute the data
  again by itself:

  - a change to how max-div selects the tuples, such as another number of iterations, or another version of max-div,
    for which the script only prints a message;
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
import importlib.metadata
from collections.abc import Collection, Iterable, Sequence
from concurrent.futures import ProcessPoolExecutor

import max_div

from sunnbear._core.problems.core import CandidateTestProblem, Formula, FormulaRegistry, ParamRecipe
from sunnbear._core.problems.core.precomputed_param_tuples import (
    PrecomputedParamTuples,
    PrecomputedParamTuplesDeclaration,
    PrecomputedParamTuplesEntry,
    PrecomputedParamTuplesStore,
)
from sunnbear._core.problems.core.stale_recipes import find_stale_recipes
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
    update_precomputed_param_tuples(shipped_formulas, needs_recompute_all=args.needs_recompute_all)
    update_fixed_test_problems(shipped_formulas, formula_numbers_to_pick_again=args.formula_numbers)
    update_precomputed_mpmath_values(needs_recompute_all=args.needs_recompute_all)


# ==================================================================================================
#  The parameter tuples of the recipes with an `n_tuples`
# ==================================================================================================
def update_precomputed_param_tuples(formulas: Iterable[Formula], *, needs_recompute_all: bool) -> None:
    """Store exactly the tuples of these formulas' recipes with an `n_tuples`, and print what changed.

    Args:
        formulas: The formulas to store tuples of. Each one that has a recipe with an `n_tuples` needs a stable id.
        needs_recompute_all: Whether max-div picks the tuples of every recipe, also where they are stored already.

    Raises:
        ArtifactError: If the artifact is missing, or its manifest is malformed.
    """
    stored_tuples = PrecomputedParamTuplesStore.load()
    _report_other_max_div_version()

    # --- find what to compute -------------------
    formulas = list(formulas)
    formula_recipe_pairs = [
        (formula, recipe) for formula in formulas for recipe in formula.recipes() if recipe.n_tuples is not None
    ]
    if needs_recompute_all:
        formula_recipe_pairs_to_compute = formula_recipe_pairs
    else:
        formula_recipe_pairs_to_compute = find_stale_recipes(formulas, stored_tuples)
    entries = []
    n_removed = len(stored_tuples.entries)
    for formula, recipe in formula_recipe_pairs:
        entry = stored_tuples.find(formula.stable_id, recipe)
        if entry is not None:
            n_removed -= 1
            if (formula, recipe) not in formula_recipe_pairs_to_compute:
                entries.append(entry)

    # --- pick the tuples ------------------------
    if formula_recipe_pairs_to_compute:
        # compile the functions of max-div once here, so that the processes of `process_pool` load them from the disk
        # cache
        max_div.numba_precompile()
        with ProcessPoolExecutor() as process_pool:
            entries += process_pool.map(_compute_entry, *zip(*formula_recipe_pairs_to_compute, strict=True))

    # --- store them -----------------------------
    if formula_recipe_pairs_to_compute or n_removed > 0:
        PrecomputedParamTuplesStore.save(PrecomputedParamTuples(entries=tuple(entries)))
    print(
        f"{PrecomputedParamTuplesDeclaration.name}: the tuples of {len(entries)} recipes, "
        f"{len(formula_recipe_pairs_to_compute)} of them picked now; {n_removed} removed"
    )


def _compute_entry(formula: Formula, recipe: ParamRecipe) -> PrecomputedParamTuplesEntry:
    """Let max-div pick the tuples of this recipe, and return them with the hash of the recipe's pool."""
    builder = formula.param_tuple_builder
    return PrecomputedParamTuplesEntry.from_recipe(
        recipe,
        formula_stable_id=formula.stable_id,
        pool_hash=builder.build_pool(recipe).compute_hash(),
        combination_indices=builder.select_combination_indices(recipe),
    )


def _report_other_max_div_version() -> None:
    """Print a message if the stored tuples were last saved with another version of max-div than the installed one.

    The artifact records 1 version, that of the last save. After a save for only some of the recipes, the tuples of the
    others can come from an older version.
    """
    version_of_last_save = PrecomputedParamTuplesStore.load_max_div_version()
    installed_version = importlib.metadata.version("max-div")
    if version_of_last_save != installed_version:
        print(
            f"{PrecomputedParamTuplesDeclaration.name}: last saved with max-div {version_of_last_save}, and "
            f"{installed_version} is installed. Some tuples can come from an even older version, because a save can "
            "pick only some of them. The option --recompute-all picks all tuples again."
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
