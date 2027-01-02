"""Drive every registered formula through its declared `FormulaTestCase` list."""

import math

import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    DensityParamConditions,
)
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.taxonomy import FormulaTaxonomyNode
from sunnbear._core.problems.core.test_cases import IntervalBoundsTestCase, InvalidTestCase, ValueTestCase

# _IDS gives each (formula, test case) pair a stable unique id
_INDEXED = [
    (formula, i, test_case) for formula in FormulaRegistry.formulas() for i, test_case in enumerate(formula.test_cases)
]
_TEST_CASES = [(formula, test_case) for formula, _, test_case in _INDEXED]
_IDS = [
    f"f{FormulaTaxonomyNode.format_number(formula.number)}:{type(test_case).__name__}:{i}"
    for formula, i, test_case in _INDEXED
]


@pytest.mark.parametrize("formula, test_case", _TEST_CASES, ids=_IDS)
def test_formula_test_case(formula, test_case):
    # --- act / assert -----------------
    match test_case:
        case ValueTestCase(params=params, x=x, c=c, expected=expected, rtol=rtol, atol=atol):
            p = formula.param_dict_to_tuple(params)
            assert formula.check_param_tuple_validity(*p)
            value = formula.bind_xc_fun(p)(x, c)
            if math.isnan(expected):
                assert math.isnan(value)
            else:
                assert math.isclose(value, expected, rel_tol=rtol, abs_tol=atol)
        case InvalidTestCase(params=params):
            assert not formula.check_param_tuple_validity(*formula.param_dict_to_tuple(params))
        case IntervalBoundsTestCase(params=params, expected=(lo, hi), rtol=rtol, atol=atol):
            got_lo, got_hi = formula.interval_bounds(*formula.param_dict_to_tuple(params))
            assert math.isclose(got_lo, lo, rel_tol=rtol, abs_tol=atol)
            assert math.isclose(got_hi, hi, rel_tol=rtol, abs_tol=atol)


# The check of a parameter tuple names only the 1st violated condition. For each formula in this dict, a tuple that
# violates one of the listed conditions always violates an earlier condition too, so the check never names the listed
# condition.
_CONDITIONS_NEVER_VIOLATED_FIRST = {
    # Where the Cauchy density is as low as 2^-1000, its formula is exactly 0 at the bounds, because both factors of its
    # denominator overflow. The function then doesn't have opposite signs at the bounds.
    (2, 8, 1, 3): {DensityParamConditions.FUNCTION_IS_NONZERO_AT_BOUNDS},
}


@pytest.mark.parametrize(
    "formula", FormulaRegistry.formulas(), ids=lambda formula: f"f{FormulaTaxonomyNode.format_number(formula.number)}"
)
def test_invalid_test_cases_violate_each_condition(formula):
    """The formula's invalid test cases violate each condition of its `param_conditions`, and no other condition, apart
    from a condition of `_CONDITIONS_NEVER_VIOLATED_FIRST`."""
    # --- arrange ----------------------
    declared_conditions = set(formula.all_param_conditions())
    invalid_param_tuples = [
        formula.param_dict_to_tuple(test_case.params)
        for test_case in formula.test_cases
        if isinstance(test_case, InvalidTestCase)
    ]

    # --- act --------------------------
    violated_conditions = {
        formula.check_param_tuple_validity(*param_tuple).violated_condition for param_tuple in invalid_param_tuples
    }

    # --- assert -----------------------
    assert violated_conditions == declared_conditions - _CONDITIONS_NEVER_VIOLATED_FIRST.get(formula.number, set())


def test_param_dict_to_tuple_rejects_unknown_params():
    # --- arrange ----------------------
    formula = FormulaRegistry.formulas()[0]

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="param_names"):
        formula.param_dict_to_tuple({"nope": 1.0})


def test_every_formula_defines_test_cases():
    # --- act --------------------------
    missing = [type(formula).__name__ for formula in FormulaRegistry.formulas() if not formula.test_cases]

    # --- assert -----------------------
    assert not missing, f"formulas with no test cases: {missing}"
