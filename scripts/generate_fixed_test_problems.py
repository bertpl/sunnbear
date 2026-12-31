"""Pick the test problems at which the tests evaluate each formula, and write them to `fixed_test_problems.csv`.

The maintainer runs this script by hand after adding a formula, and after changing the parameters of a formula or the
conditions on them. A change to a recipe needs no run.

For each formula, the script picks test problems of the formula's recipes that together reach 5 values of each
parameter. In the sorted list of the parameter's distinct values in the recipes, these are the first, the last, and
those 25%, 50% and 75% of the way through.

An error that shows at a run of adjacent values of 1 parameter, covering at least 25% of that list, then shows in at
least 1 of the picked test problems, if the error does not depend on the other parameters.

Usage:

    uv run python -m scripts.generate_fixed_test_problems            # every formula without fixed test problems
    uv run python -m scripts.generate_fixed_test_problems 2.7.4.1    # the formulas with these numbers

Run it as a module, with `-m`: as a file, it can't import from `tests/`.
"""

import argparse
from collections.abc import Sequence

from sunnbear._core.problems.core import CandidateTestProblem, Formula, FormulaRegistry
from sunnbear._core.utils.class_origin import is_sunnbear_module
from tests.problems.helpers.fixed_test_problems import has_fixed_test_problems, write_fixed_test_problems

_SHARES_OF_VALUES = (0.0, 0.25, 0.5, 0.75, 1.0)


def main() -> None:
    """Pick and write the test problems of the formulas, and print which formulas were written."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "formula_numbers",
        nargs="*",
        type=Formula.parse_number,
        metavar="formula_number",
        help=(
            "the number of a formula whose test problems in the file are replaced; without numbers, the script adds "
            "test problems for every formula that has none in the file"
        ),
    )
    args = parser.parse_args()
    if args.formula_numbers:
        formulas = [FormulaRegistry.formula_from_number(number) for number in args.formula_numbers]
    else:
        formulas = [
            formula
            for formula in FormulaRegistry.formulas()
            if is_sunnbear_module(type(formula).__module__) and not has_fixed_test_problems(formula)
        ]

    test_problems = []
    for formula in formulas:
        picked_test_problems = pick_test_problems(formula.build_all_candidates())
        print(f"{formula.label}: {len(picked_test_problems)} test problems", flush=True)
        test_problems += picked_test_problems
    write_fixed_test_problems(test_problems)
    print(f"wrote {len(test_problems)} test problems of {len(formulas)} formulas")


def pick_test_problems(candidates: Sequence[CandidateTestProblem]) -> list[CandidateTestProblem]:
    """Return candidates that together reach each parameter's values at `_SHARES_OF_VALUES` of its sorted values.

    A greedy search repeatedly picks the candidate with the most values that no picked candidate has yet; on a tie, it
    picks the first one. If no parameter has more than 1 value, the result is the first candidate.
    """
    missing_values: set[tuple[int, float]] = set()
    for i_param, values_of_param in enumerate(zip(*(c.id.param_values for c in candidates), strict=True)):
        values = sorted(set(values_of_param))
        # a parameter with 1 value adds nothing, because every candidate reaches that value
        if len(values) > 1:
            missing_values |= {(i_param, values[round(share * (len(values) - 1))]) for share in _SHARES_OF_VALUES}

    picked_test_problems = []
    while missing_values:
        best = max(candidates, key=lambda c: len(missing_values.intersection(enumerate(c.id.param_values))))
        picked_test_problems.append(best)
        missing_values -= set(enumerate(best.id.param_values))
    if picked_test_problems:
        return picked_test_problems
    else:
        return [candidates[0]]


if __name__ == "__main__":
    main()
