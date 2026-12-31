"""The formulas agree with mpmath, at the values from the families' ``mpmath_comparison_specs.py`` modules.

`pytest -k "[2.7.8."` runs the comparisons of 1 family, by the number that its formulas share. The bracket and the last
dot are needed, because ``-k`` also matches a number inside a longer one.
"""

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.taxonomy import FormulaTaxonomyNode
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

from .spec_collection import collect_mpmath_comparison_specs


@pytest.mark.parametrize(
    "spec",
    list(collect_mpmath_comparison_specs()),
    ids=lambda spec: FormulaTaxonomyNode.format_number(spec.formula_number),
)
def test_formula_agrees_with_mpmath(spec):
    """At each fixed test problem, the formula is within the spec's tolerance of mpmath."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(spec.formula_number)

    # --- act / assert -----------------
    for test_problem in load_fixed_test_problems(formula):
        assert spec.find_disagreements(test_problem) == [], test_problem.id
