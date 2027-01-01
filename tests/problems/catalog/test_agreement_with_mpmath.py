"""The formulas agree with mpmath, at the values from the families' ``mpmath_comparison_specs.py`` modules.

mpmath's values are precomputed, in the families' files ``precomputed_mpmath_values.json``.

`pytest -k "[2.7.8."` runs the comparisons of 1 family, by the number that its formulas share. The bracket and the last
dot are needed, because ``-k`` also matches a number inside a longer one.
"""

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.taxonomy import FormulaTaxonomyNode
from tests.problems.helpers import fixed_test_problems
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems
from tests.problems.helpers.precomputed_mpmath_values import load_precomputed_mpmath_values

from .spec_collection import collect_mpmath_comparison_specs


@pytest.mark.parametrize(
    "spec",
    list(collect_mpmath_comparison_specs()),
    ids=lambda spec: FormulaTaxonomyNode.format_number(spec.formula_number),
)
def test_formula_agrees_with_mpmath(spec):
    """At each fixed test problem, the formula is within the spec's tolerance of mpmath.

    With pytest's option `--include-slow-tests`, the test runs on every test problem of the formula's recipes. mpmath's
    values are then computed in the test, because the files hold only those of the fixed test problems.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(spec.formula_number)
    precomputed_values = load_precomputed_mpmath_values()[formula.stable_id]

    # --- act / assert -----------------
    for test_problem in load_fixed_test_problems(formula):
        if fixed_test_problems.needs_every_test_problem:
            mpmath_values = spec.compute_mpmath_values(test_problem)
        else:
            mpmath_values = precomputed_values.values_by_param_values[test_problem.id.param_values]
        assert spec.find_disagreements(test_problem, mpmath_values) == [], test_problem.id


def test_precomputed_mpmath_values_are_up_to_date(monkeypatch):
    """The files hold mpmath's values of exactly the formulas with a spec, and none of these values is stale."""
    # --- arrange ----------------------
    monkeypatch.setattr(fixed_test_problems, "needs_every_test_problem", False)
    formulas_and_specs = [
        (FormulaRegistry.formula_from_number(spec.formula_number), spec) for spec in collect_mpmath_comparison_specs()
    ]

    # --- act --------------------------
    values_by_stable_id = load_precomputed_mpmath_values()

    # --- assert -----------------------
    stable_ids = {formula.stable_id for formula, _ in formulas_and_specs}
    assert values_by_stable_id.keys() == stable_ids, "Run `make precomputed-data`."
    for formula, spec in formulas_and_specs:
        # another test checks that each formula accepts its fixed test problems
        test_problems = load_fixed_test_problems(formula, needs_validation=False)
        is_stale = values_by_stable_id[formula.stable_id].is_stale(spec, test_problems)
        assert not is_stale, f"The values of {formula.label} are stale. Run `make precomputed-data`."
