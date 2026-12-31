"""Pick the fixed test problems of formulas, and write them to the file that the tests of the formulas read them from.

The maintainer runs this script by hand after adding a formula, and after changing the parameters of a formula or the
conditions on them. A change to a recipe needs no run.

For each formula, the script picks test problems of the formula's recipes that together reach 5 evenly spread values of
each parameter: the smallest, the largest, and those at a quarter, half and three quarters of the values that the
recipes give the parameter. An error that shows in at least a quarter of the values of 1 parameter then shows in at
least 1 of the picked test problems.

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
        help="the number of a formula whose rows are replaced; by default, every formula without rows gets them",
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
        picked = pick_test_problems(formula.build_all_candidates())
        print(f"{formula.label}: {len(picked)} test problems", flush=True)
        test_problems += picked
    write_fixed_test_problems(test_problems)
    print(f"wrote {len(test_problems)} test problems of {len(formulas)} formulas")


def pick_test_problems(candidates: Sequence[CandidateTestProblem]) -> list[CandidateTestProblem]:
    """Return candidates that together reach the 5 evenly spread values of each parameter.

    A greedy search picks, again and again, the first candidate that reaches the most values that are still missing. A
    formula with 1 candidate gets that one.
    """
    missing_values: set[tuple[int, float]] = set()
    for i_param, values_of_param in enumerate(zip(*(c.id.param_values for c in candidates), strict=True)):
        values = sorted(set(values_of_param))
        # a parameter with 1 value adds nothing, because every candidate reaches that value
        if len(values) > 1:
            missing_values |= {(i_param, values[round(share * (len(values) - 1))]) for share in _SHARES_OF_VALUES}

    picked = []
    while missing_values:
        best = max(candidates, key=lambda c: len(missing_values.intersection(enumerate(c.id.param_values))))
        picked.append(best)
        missing_values -= set(enumerate(best.id.param_values))
    if picked:
        return picked
    else:
        return [candidates[0]]


if __name__ == "__main__":
    main()
