"""snuffled's diagnostics reject a test problem by the same rules in every stage that runs snuffled.

`extract_properties_or_rejection_reason` extracts the requested properties and every diagnostic of 1 analysis, at 1
tuple of the Monte Carlo tuple set, and rejects the test problem by the rules that its docstring lists.
`MAX_ZERO_WIDTH` is the width of the widest region around a root where f is exactly 0.
"""

from collections.abc import Sequence

from snuffled import Diagnostic, Snuffler

from .function_evaluation_error import FunctionEvaluationError

# snuffled's `MAX_ZERO_WIDTH` is 1 float spacing at a root without an exact 0, and 2 at a root with 1 float where f is
# exactly 0.
#
# At `MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO`, the largest bound-to-width ratio that validation accepts, `xtol` spans
# the fewest float spacings at the root. At that ratio, this fraction of `xtol` stays well above 2 float spacings, so
# that a root with 1 float where f is exactly 0 is not rejected.
MAX_ZERO_WIDTH_IN_XTOL = 1 / 16
# Each flag of snuffled's diagnostics maps to the reason that rejects a test problem when the flag is above 0. The
# rules test the flags in this order, NaN first, because snuffled leaves its other diagnostics unspecified when f
# returns NaN.
FLAG_REJECTION_REASONS = {
    Diagnostic.NAN_VALUES_DETECTED: "snuffled_nan_values_detected",
    Diagnostic.INF_VALUES_DETECTED: "snuffled_inf_values_detected",
    Diagnostic.NO_ZEROS_DETECTED: "snuffled_no_zeros_detected",
    Diagnostic.INTERVAL_NOT_BRACKETING_READY: "snuffled_interval_not_bracketing_ready",
    Diagnostic.ALL_ROOTS_TOO_CLOSE_TO_EDGE: "snuffled_all_roots_too_close_to_edge",
}


def extract_properties_or_rejection_reason(
    snuffler: Snuffler, properties: Sequence[str], *, xtol: float
) -> dict[str, float] | str:
    """Return `properties` from `snuffler`'s analysis, or the reason that its diagnostics reject the test problem.

    The NaN and inf flags cover every value that f returned during the analysis. When `properties` is empty,
    snuffled computes only its diagnostics, which evaluates f at fewer x-values, so the NaN and inf flags cover fewer
    values.

    The function tests the rules in this order:

    1. f raises;
    2. snuffled raises an `ArithmeticError`;
    3. a flag is above 0, with the flags in the order of `FLAG_REJECTION_REASONS`;
    4. the widest region of exact zeros exceeds `MAX_ZERO_WIDTH_IN_XTOL` times `xtol`.

    Any other exception from snuffled propagates.

    Args:
        snuffler: An analysis that `SnuffledAnalysisBudget.build_snuffler` built, which raises `FunctionEvaluationError`
            when f raises.
        properties: The names of snuffled's properties to return, such as members of `FunctionProperty` and
            `RootProperty`; empty to read only the diagnostics. Any non-empty sequence makes snuffled compute every
            property that snuffled defines, so asking for fewer properties saves no time.
        xtol: The `xtol` of the analysis's tuple.

    Returns:
        The value of each of `properties`, keyed by its name and in the order of `properties`, or the reason of the
        first rule that holds.
    """
    try:
        if properties:
            snuffled_values = snuffler.extract_all()
        else:
            # Computing the diagnostics alone takes a fraction of the time of `extract_all`.
            snuffled_values = snuffler.extract_diagnostics()
    except FunctionEvaluationError:
        return "snuffled_f_raises"
    except ArithmeticError:
        # An arithmetic error in snuffled comes from the magnitudes of f's values on this test problem, such as values
        # so small that snuffled's tolerances underflow to 0, so only this test problem is rejected.
        #
        # Any other exception from snuffled points to a defect that would affect many test problems, so the exception
        # propagates and stops the pipeline run. An arithmetic error that f itself raises reaches this function as
        # `FunctionEvaluationError`.
        return "snuffled_arithmetic_exception"
    for flag, reason in FLAG_REJECTION_REASONS.items():
        if snuffled_values[flag] > 0:
            return reason
    if snuffled_values[Diagnostic.MAX_ZERO_WIDTH] > MAX_ZERO_WIDTH_IN_XTOL * xtol:
        return "snuffled_max_zero_width_too_large"
    else:
        return {prop: snuffled_values[prop] for prop in properties}
