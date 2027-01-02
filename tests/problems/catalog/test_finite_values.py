"""The formulas are finite at their poles and around the ends of their domain, at the x-values and the values of ``c``
from the families' ``finite_values_specs.py`` modules.

`pytest -k "[2.7.2."` runs the checks of 1 family, by the number that its formulas share. The bracket and the last dot
are needed, because ``-k`` also matches a number inside a longer one.
"""

import math
from types import SimpleNamespace

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.taxonomy import FormulaTaxonomyNode
from tests.problems.helpers.finite_values import FiniteValuesSpec
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

from .spec_collection import collect_finite_values_specs


@pytest.mark.parametrize(
    "spec",
    list(collect_finite_values_specs()),
    ids=lambda spec: FormulaTaxonomyNode.format_number(spec.formula_number),
)
def test_formula_is_finite_where_it_could_fail(spec):
    """At every fixed test problem, the formula's values stay within the limit at each x and ``c`` of the spec."""
    # --- arrange ----------------------
    test_problems = load_fixed_test_problems(FormulaRegistry.formula_from_number(spec.formula_number))

    # --- act / assert -----------------
    assert any(tuple(spec.x_and_c_values(test_problem)) for test_problem in test_problems)
    for test_problem in test_problems:
        assert spec.find_values_beyond_limit(test_problem) == [], test_problem.id


def test_a_spec_finds_each_kind_of_value_beyond_the_limit():
    """Values beyond the default `highest_abs_value`, infinity, NaN and the errors of plain Python are all found."""
    # --- arrange ----------------------
    function_by_x = {
        0.0: lambda: 1e150,
        1.0: lambda: -1.1e150,
        2.0: lambda: math.inf,
        3.0: lambda: math.nan,
        4.0: lambda: 1.0 / 0.0,
        5.0: lambda: math.log(-1.0),
        6.0: lambda: math.exp(1e3),
    }
    test_problem = SimpleNamespace(xc_fun=lambda x, _c: function_by_x[x]())
    spec = FiniteValuesSpec(formula_number=(99, 1), x_and_c_values=lambda _problem: [(x, 0.0) for x in function_by_x])

    # --- act / assert -----------------
    assert spec.find_values_beyond_limit(test_problem) == [(x, 0.0) for x in function_by_x if x > 0.0]
