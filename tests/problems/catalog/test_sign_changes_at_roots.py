"""The formulas change sign next to their roots, at the x-values and the values of ``c`` from the families'
``sign_change_specs.py`` modules.

`pytest -k "[2.7.4."` runs the checks of 1 family, by the number that its formulas share. The bracket and the last dot
are needed, because ``-k`` also matches a number inside a longer one.
"""

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.taxonomy import FormulaTaxonomyNode
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

from .spec_collection import collect_sign_change_specs


@pytest.mark.parametrize(
    "spec",
    list(collect_sign_change_specs()),
    ids=lambda spec: FormulaTaxonomyNode.format_number(spec.formula_number),
)
def test_formula_changes_sign_next_to_its_roots(spec):
    """At every fixed test problem that the spec checks, the formula has the expected signs."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(spec.formula_number)
    test_problems = [problem for problem in load_fixed_test_problems(formula) if spec.is_checked(problem)]

    # --- act / assert -----------------
    assert test_problems
    for test_problem in test_problems:
        assert spec.find_sign_errors(test_problem) == [], test_problem.id
