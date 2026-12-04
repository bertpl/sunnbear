"""`extract_properties_or_rejection_reason` returns the requested properties of an analysis that its diagnostics pass,
rejects a test problem on an arithmetic error in snuffled, and the flags of the rules cover every diagnostic of snuffled
except the zero width.

The other rules are tested through validation's snuffled diagnostics check, 1 test problem per rule. The rule for
snuffled's arithmetic errors is tested here with a stub analysis: no test problem makes snuffled raise during that
check, which reads only the diagnostics.
"""

import pytest
from snuffled import Diagnostic, FunctionProperty, RootProperty

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS, MCSolveSettings
from sunnbear._core.benchmark.suites.pipeline.snuffled_analysis import (
    FLAG_REJECTION_REASONS,
    SnuffledAnalysisBudget,
    extract_properties_or_rejection_reason,
)
from sunnbear._core.problems.core import CRange, FormulaRegistry
from tests.benchmark.suites.pipeline.example_formulas import define_formula_cls


class _RaisingSnuffler:
    """`_RaisingSnuffler` stands in for an analysis in which snuffled raises `exception` at every extraction."""

    def __init__(self, exception: type[Exception]) -> None:
        self.exception = exception

    def extract(self, prop: str) -> float:
        """Raise the exception, as snuffled would while it computes `prop`."""
        raise self.exception(f"snuffled raised while computing {prop}")


def test_an_analysis_that_passes_returns_the_requested_properties(isolated_formula_registry):
    """For a test problem with 1 simple root, the result holds a value in [0, 1] for each requested property."""
    # --- arrange ----------------------
    define_formula_cls((99, 941), lambda x, c: x - c - 1 / 3, -1.0, 1.0)
    problem = FormulaRegistry.candidate_from_id("f99.941").calibrated(CRange(c_min=-0.5, c_max=0.5))
    mc_solve_settings = MCSolveSettings.from_test_problem(
        problem, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS, mc_tuples=load_mc_tuples(MCTuplesSize.SIZE_16)
    )
    snuffler = SnuffledAnalysisBudget.LOW.build_snuffler(problem, mc_solve_settings=mc_solve_settings, mc_sample_idx=0)
    properties = [*RootProperty, *FunctionProperty]

    # --- act --------------------------
    result = extract_properties_or_rejection_reason(snuffler, properties, xtol=float(mc_solve_settings.xtols[0]))

    # --- assert -----------------------
    assert isinstance(result, dict)
    assert list(result) == properties
    assert all(0.0 <= value <= 1.0 for value in result.values())


@pytest.mark.parametrize("exception", [ZeroDivisionError, OverflowError, FloatingPointError])
def test_an_arithmetic_error_in_snuffled_rejects_the_test_problem(exception):
    """An `ArithmeticError` that snuffled raises rejects the test problem as `snuffled_arithmetic_exception`."""
    # --- arrange ----------------------
    snuffler = _RaisingSnuffler(exception)

    # --- act --------------------------
    result = extract_properties_or_rejection_reason(snuffler, [FunctionProperty.NON_MONOTONIC], xtol=1e-12)

    # --- assert -----------------------
    assert result == "snuffled_arithmetic_exception"


@pytest.mark.parametrize("exception", [ValueError, TypeError])
def test_another_exception_in_snuffled_propagates(exception):
    """An exception from snuffled that is not an `ArithmeticError` propagates."""
    # --- arrange ----------------------
    snuffler = _RaisingSnuffler(exception)

    # --- act / assert -----------------
    with pytest.raises(exception):
        extract_properties_or_rejection_reason(snuffler, [FunctionProperty.NON_MONOTONIC], xtol=1e-12)


def test_the_flags_cover_every_diagnostic_except_the_max_zero_width():
    """`FLAG_REJECTION_REASONS` maps every diagnostic of snuffled except `MAX_ZERO_WIDTH` to a reason."""
    # --- act / assert -----------------
    assert set(FLAG_REJECTION_REASONS) == set(Diagnostic) - {Diagnostic.MAX_ZERO_WIDTH}
