"""The formulas agree with mpmath, at the values that the modules ``mpmath_comparison_specs.py`` of the families name.

`pytest -k "2.7.8"` runs the comparisons of 1 family, by the number that its formulas share.
"""

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.taxonomy import FormulaTaxonomyNode
from tests.problems.catalog.spec_collection import collect_mpmath_comparison_specs
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe


@pytest.mark.parametrize(
    "spec",
    list(collect_mpmath_comparison_specs()),
    ids=lambda spec: FormulaTaxonomyNode.format_number(spec.formula_number),
)
def test_formula_agrees_with_mpmath(spec):
    """At each test problem that the spec selects, the formula is within the spec's tolerance of mpmath."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(spec.formula_number)
    if spec.takes_every_test_problem:
        test_problems = formula.build_all_candidates()
    else:
        test_problems = first_middle_and_last_candidate_per_recipe(formula)

    # --- act / assert -----------------
    for test_problem in test_problems:
        assert spec.find_disagreements(test_problem) == [], test_problem.id
