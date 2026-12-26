"""`calibrate_c_range` finds the widest c-range whose bounds lie on its grid of powers of 2 and in which both endpoint
values keep their signs and more than 1/10 of their magnitudes at ``c = 0``, or returns the reason of the step that
rejects the candidate."""

import math

import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuples
from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation import check2_c_range_calibration
from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation.check2_c_range_calibration import (
    CALIBRATION_BENCHMARK_C_VALUES_OF_1_SIGN,
    CALIBRATION_C_RANGE_TOO_NARROW,
    CALIBRATION_FAILS_AT_BENCHMARK_C_VALUES,
    CALIBRATION_FAILS_AT_FIRST_PROBE,
    CALIBRATION_NO_BOUND_FOUND,
    CALIBRATION_NO_SIGN_CHANGE_WITHIN_LIMIT_AT_0,
    GRID_STEPS_PER_DOUBLING,
    MAX_LOG2_SIDE_RATIO,
    CRangeCondition,
    EndpointValueRatios,
    calibrate_c_range,
)
from sunnbear._core.problems.core import CRange, ParamNotation
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE

# The 2 c-values of this tuple set lie inside every c-range of these tests, except where a test chooses its own.
_MC_TUPLES = MCTuples(u=[0.5, 0.5], v=[0.25, 0.75])

# The tests read the calibration's own conversion of a grid index, so that they do not keep a second copy of its
# formula.
_abs_c_of_grid_index = check2_c_range_calibration.CRangeSideSearch.abs_c_of_grid_index


# On [-1, 1], `_step_xc_fun` gives the c-range [-2^-0.01, 2^-0.01] exactly: the doubling first fails at abs(c) = 1, and
# the halving over the grid indices between those of 2^-1 and 2^0 ends at 2^-0.01, the c-value on the grid just below 1.
_STEP_C_MAX = _abs_c_of_grid_index(-1)


def _step_xc_fun(x: float, c: float) -> float:
    """Return ``x`` for ``abs(c) < 1``, and NaN, which fails the condition, elsewhere."""
    if abs(c) < 1.0:
        return x
    else:
        return math.nan


@pytest.mark.parametrize(
    "xc_fun",
    [
        pytest.param(lambda x, c: x - c, id="increasing"),
        pytest.param(lambda x, c: c - x, id="decreasing"),
    ],
)
def test_the_c_range_ends_at_the_last_grid_value_where_an_endpoint_value_keeps_1_10_of_its_value_at_0(xc_fun):
    """For ``x - c`` and ``c - x`` on [-1, 1], an endpoint value falls to 1/10 of its value at ``c = 0`` at
    ``abs(c) = 0.9``, so each bound is the largest c-value on the grid below 0.9, which spells as a power of 2."""
    # --- arrange ----------------------
    grid_index_expected = math.floor(GRID_STEPS_PER_DOUBLING * math.log2(0.9))
    c_max_expected = _abs_c_of_grid_index(grid_index_expected)

    # --- act --------------------------
    c_range = calibrate_c_range(xc_fun, -1.0, 1.0, mc_tuples=_MC_TUPLES)

    # --- assert -----------------------
    assert c_range == CRange(c_min=-c_max_expected, c_max=c_max_expected)
    assert c_max_expected < 0.9 < _abs_c_of_grid_index(grid_index_expected + 1)
    assert ParamNotation.spell_value_canonically(c_range.c_max) == "2^-0.16"
    assert ParamNotation.spell_value_canonically(c_range.c_min) == "-2^-0.16"


@pytest.mark.parametrize(
    "xc_fun, a, b, mc_tuples, reason_expected",
    [
        # Step 1: f(a, 0) and f(b, 0) are not both within the limit and nonzero, with opposite signs.
        pytest.param(
            lambda x, c: x + 2.0, -1.0, 1.0, _MC_TUPLES, CALIBRATION_NO_SIGN_CHANGE_WITHIN_LIMIT_AT_0, id="same_sign"
        ),
        pytest.param(
            lambda x, c: x, 0.0, 1.0, _MC_TUPLES, CALIBRATION_NO_SIGN_CHANGE_WITHIN_LIMIT_AT_0, id="zero_at_a"
        ),
        pytest.param(
            lambda x, c: x if x > 0.0 else math.nan,
            -1.0,
            1.0,
            _MC_TUPLES,
            CALIBRATION_NO_SIGN_CHANGE_WITHIN_LIMIT_AT_0,
            id="nan_at_a",
        ),
        pytest.param(
            lambda x, c: math.log(x + 2.0),
            -2.0,
            1.0,
            _MC_TUPLES,
            CALIBRATION_NO_SIGN_CHANGE_WITHIN_LIMIT_AT_0,
            id="raises_at_a",
        ),
        pytest.param(
            lambda x, c: (x + 0.5) ** 0.5 - 1.0,
            -1.0,
            1.0,
            _MC_TUPLES,
            CALIBRATION_NO_SIGN_CHANGE_WITHIN_LIMIT_AT_0,
            id="complex_at_a",
        ),
        pytest.param(
            lambda x, c: 1.01 * HIGHEST_ABS_FUNCTION_VALUE * x,
            -1.0,
            0.5,
            _MC_TUPLES,
            CALIBRATION_NO_SIGN_CHANGE_WITHIN_LIMIT_AT_0,
            id="beyond_the_limit_at_a",
        ),
        # Step 2: an endpoint value changes sign at abs(c) = 1e-10, below the first probe.
        pytest.param(
            lambda x, c: x - 1e10 * c,
            -1.0,
            1.0,
            _MC_TUPLES,
            CALIBRATION_FAILS_AT_FIRST_PROBE,
            id="sign_change_below_the_first_probe",
        ),
        # Step 3: the condition still holds at the last probe on a side of c = 0.
        pytest.param(lambda x, c: x, -1.0, 1.0, _MC_TUPLES, CALIBRATION_NO_BOUND_FOUND, id="no_bound_on_both_sides"),
        pytest.param(
            lambda x, c: x - c if c < 0.0 else x,
            -1.0,
            1.0,
            _MC_TUPLES,
            CALIBRATION_NO_BOUND_FOUND,
            id="no_bound_on_the_positive_side",
        ),
        # Step 6: f(1, c) = 1 - 1e7*c falls to 1/10 of f(1, 0) at c = 9e-8, and f(-1, c) falls to 1/10 of f(-1, 0) at
        # c = -9e-8, so the bounds lie just inside abs(c) = 9e-8 and the c-range is about 1.8e-7 wide.
        pytest.param(
            lambda x, c: x - 1e7 * c,
            -1.0,
            1.0,
            _MC_TUPLES,
            CALIBRATION_C_RANGE_TOO_NARROW,
            id="c_range_narrower_than_the_minimum",
        ),
        # Step 7: the c-range of x - c is symmetric about 0, so v = 0.5 maps to c = 0 and v = 0.75 to a positive c,
        # and no c-value is negative.
        pytest.param(
            lambda x, c: x - c,
            -1.0,
            1.0,
            MCTuples(u=[0.5, 0.5], v=[0.5, 0.75]),
            CALIBRATION_BENCHMARK_C_VALUES_OF_1_SIGN,
            id="no_negative_c_value",
        ),
    ],
)
def test_calibration_rejects_a_candidate_with_the_reason_of_the_step_that_fails(
    xc_fun, a, b, mc_tuples, reason_expected
):
    """Steps 1 to 3, 6 and 7 each reject a candidate that fails there, with that step's reason."""
    # --- act --------------------------
    result = calibrate_c_range(xc_fun, a, b, mc_tuples=mc_tuples)

    # --- assert -----------------------
    assert result == reason_expected


def test_the_c_range_ends_where_an_endpoint_value_reaches_the_limit():
    """The c-range ends at the last grid value where the endpoint value is at most `HIGHEST_ABS_FUNCTION_VALUE`."""

    # --- arrange ----------------------
    # On the positive side, f(1, c) grows and f(-1, c) stays at -1, so only the limit on the size of the endpoint values
    # ends the c-range.
    def xc_fun(x: float, c: float) -> float:
        if x < 0.0:
            return x
        else:
            return 2.0 ** (1000.0 * c)

    # The negative side is far narrower than the positive one, so only a v close to 0 maps to a negative c-value.
    mc_tuples = MCTuples(u=[0.5, 0.5], v=[0.005, 0.75])

    # --- act --------------------------
    c_range = calibrate_c_range(xc_fun, -1.0, 1.0, mc_tuples=mc_tuples)

    # --- assert -----------------------
    grid_index_next = round(GRID_STEPS_PER_DOUBLING * math.log2(c_range.c_max)) + 1
    assert xc_fun(1.0, c_range.c_max) <= HIGHEST_ABS_FUNCTION_VALUE
    assert xc_fun(1.0, _abs_c_of_grid_index(grid_index_next)) > HIGHEST_ABS_FUNCTION_VALUE


def test_the_wider_side_of_the_c_range_is_capped_at_2_to_the_max_log2_side_ratio_times_the_narrower_side():
    """The positive side is capped at ``2^MAX_LOG2_SIDE_RATIO`` times the negative side.

    For ``c < 0`` the endpoint value at ``x = -1`` falls to 1/10 of its value at ``c = 0`` at ``c = -9e-7``, and for
    ``c > 0`` the endpoint value at ``x = 1`` falls to 1/10 of its value only at ``c = 0.9``, so without the cap the
    positive side would be wider.
    """

    # --- arrange ----------------------
    def xc_fun(x: float, c: float) -> float:
        if c < 0.0:
            return x - 1e6 * c
        else:
            return x - c

    grid_index_negative_side = math.floor(GRID_STEPS_PER_DOUBLING * math.log2(9e-7))
    grid_index_cap = grid_index_negative_side + MAX_LOG2_SIDE_RATIO * GRID_STEPS_PER_DOUBLING
    # The negative side holds about 1/(1 + 2^MAX_LOG2_SIDE_RATIO) of the capped c-range, so v = 0.0005 maps to a
    # negative c-value.
    mc_tuples = MCTuples(u=[0.5, 0.5], v=[0.0005, 0.75])

    # --- act --------------------------
    c_range = calibrate_c_range(xc_fun, -1.0, 1.0, mc_tuples=mc_tuples)

    # --- assert -----------------------
    assert c_range == CRange(
        c_min=-_abs_c_of_grid_index(grid_index_negative_side), c_max=_abs_c_of_grid_index(grid_index_cap)
    )


@pytest.mark.parametrize(
    "max_returns_to_halving, result_expected",
    [
        pytest.param(
            check2_c_range_calibration.MAX_RETURNS_TO_HALVING,
            CRange(c_min=-_STEP_C_MAX, c_max=0.25),
            id="narrows_the_c_range",
        ),
        pytest.param(0, CALIBRATION_FAILS_AT_BENCHMARK_C_VALUES, id="rejects_after_the_last_return"),
    ],
)
def test_a_benchmark_c_value_that_fails_narrows_the_c_range_or_rejects_the_candidate(
    max_returns_to_halving, result_expected, monkeypatch
):
    """The condition fails within (0.25, 0.5), between 2 probes, so the search misses it.

    The benchmark c-value of about 0.4 fails, and the return to the halving narrows the range on the positive side to
    0.25, the probe below it, because the condition fails at every c-value on the grid between 0.25 and 0.4.

    With no return to the halving allowed, that c-value rejects the candidate."""

    # --- arrange ----------------------
    def xc_fun(x: float, c: float) -> float:
        if 0.25 < c < 0.5:
            return math.nan
        else:
            return _step_xc_fun(x, c)

    monkeypatch.setattr(check2_c_range_calibration, "MAX_RETURNS_TO_HALVING", max_returns_to_halving)
    # On [-2^-0.01, 2^-0.01], v = 0.7 maps to c = 0.397, which fails; v = 0.2 and v = 0.95 map to c = -0.596 and
    # c = 0.894, which pass. On the narrowed c-range, v = 0.95 still maps to a positive c-value, 0.188, so step 7
    # does not reject the candidate.
    mc_tuples = MCTuples(u=[0.5, 0.5, 0.5], v=[0.7, 0.2, 0.95])

    # --- act --------------------------
    result = calibrate_c_range(xc_fun, -1.0, 1.0, mc_tuples=mc_tuples)

    # --- assert -----------------------
    assert result == result_expected


def test_calibration_rejects_a_candidate_when_a_benchmark_c_value_closer_to_0_than_the_first_probe_fails():
    """When a benchmark c-value closer to 0 than the first probe fails, no c-value on the grid between it and 0 meets
    the condition, so no return to the halving can place a bound below it."""

    # --- arrange ----------------------
    def xc_fun(x: float, c: float) -> float:
        if 0.0 < c < 2.0**-33:
            return math.nan
        else:
            return _step_xc_fun(x, c)

    # On [-2^-0.01, 2^-0.01], v = 0.5 + 2^-40 maps to c of about 2^-39, between 0 and 2^-33.
    mc_tuples = MCTuples(u=[0.5, 0.5], v=[0.5 + 2.0**-40, 0.2])

    # --- act --------------------------
    result = calibrate_c_range(xc_fun, -1.0, 1.0, mc_tuples=mc_tuples)

    # --- assert -----------------------
    assert result == CALIBRATION_FAILS_AT_BENCHMARK_C_VALUES


@pytest.mark.parametrize(
    "c, ratios_expected",
    [
        pytest.param(0.5, EndpointValueRatios(ratio_at_a=1.5, ratio_at_b=0.5), id="finite_values"),
        pytest.param(2.0, EndpointValueRatios(ratio_at_a=3.0, ratio_at_b=-1.0), id="sign_change_at_b"),
        pytest.param(-3.0, EndpointValueRatios(ratio_at_a=-2.0, ratio_at_b=None), id="nan_at_b"),
        pytest.param(5.0, EndpointValueRatios(ratio_at_a=None, ratio_at_b=-4.0), id="raises_at_a"),
        pytest.param(-7.0, EndpointValueRatios(ratio_at_a=-6.0, ratio_at_b=None), id="beyond_the_limit_at_b"),
    ],
)
def test_the_endpoint_value_ratios_are_none_only_at_a_bound_without_a_value_within_the_limit(c, ratios_expected):
    """A ratio is None only at a bound where the function returns NaN, raises or exceeds the limit."""

    # --- arrange ----------------------
    def xc_fun(x: float, c: float) -> float:
        if c == -3.0 and x > 0.0:
            return math.nan
        elif c == 5.0 and x < 0.0:
            raise ValueError("math domain error")
        elif c == -7.0 and x > 0.0:
            return 1.01 * HIGHEST_ABS_FUNCTION_VALUE
        else:
            return x - c

    # --- act --------------------------
    ratios = CRangeCondition(xc_fun, -1.0, 1.0).compute_endpoint_value_ratios(c)

    # --- assert -----------------------
    assert ratios == ratios_expected
