"""c-range calibration finds the c-range of a candidate, and rejects a candidate for which it finds none.

A candidate's c-range ``[c_min, c_max]``, with ``c_min < 0 < c_max``, is the range within which the benchmark samples
``c``.

Calibration searches the widest range in which every c-value meets 1 condition: ``abs(f(a, c))`` and
``abs(f(b, c))`` are at most the limit `HIGHEST_ABS_FUNCTION_VALUE`, and
``min(r_a, r_b) > MIN_ENDPOINT_VALUE_RATIO``, with ``r_a = f(a, c)/f(a, 0)`` and ``r_b = f(b, c)/f(b, 0)``. The
condition gives 4 things:

- **Signs:** each endpoint value keeps its sign from ``c = 0``, so ``f(a, c)`` and ``f(b, c)`` have opposite signs,
  and the function keeps the orientation that it has at ``c = 0``, increasing or decreasing.
- **Margin:** each endpoint value keeps more than the fraction `MIN_ENDPOINT_VALUE_RATIO` of its magnitude at
  ``c = 0``, so the root stays away from both endpoints. The margin also makes the range finite for a formula whose
  endpoint values shrink as ``abs(c)`` grows.
- **Limited values:** the endpoint values are finite, and so far below the largest float64 value that a solver can
  square them. The condition does not check the values inside the interval. A formula must therefore limit its values
  itself if they can be larger inside the interval than at its bounds.
- **Overflow and underflow:** a ratio that overflows or underflows still compares correctly with
  `MIN_ENDPOINT_VALUE_RATIO`, while the product ``f(a, c) * f(b, c)``, the usual sign-change test, can underflow to 0,
  as ``1e-170 * -1e-170`` does.

The search considers only bounds on a grid: ``abs(c) = 2^(k/GRID_STEPS_PER_DOUBLING)``, where the integer ``k`` is
the c-value's grid index. Each bound is thus a power of 2 that `ParamNotation.spell_value_canonically` spells exactly,
such as ``2^-3.47``, with no rounding after the search.

No search can check every c-value in a range, so the search ends by checking the c-values that the benchmark samples.
`calibrate_c_range` runs these steps, steps 2 to 4 on each side of ``c = 0`` separately:

1. Require ``f(a, 0)`` and ``f(b, 0)`` to be within the limit, nonzero and of opposite signs, because the ratios divide
   by them.
2. Probe the grid index `FIRST_PROBE_GRID_INDEX`; the condition must hold there.
3. Double ``abs(c)`` until the condition fails, at most `MAX_DOUBLINGS` times; a doubling adds
   `GRID_STEPS_PER_DOUBLING` to the grid index, so every probe lies on the grid.
4. Among the c-values evaluated so far on that side, take the c-value closest to 0 at which the condition fails, and
   the largest grid index whose c-value lies closer to 0 than that failing c-value and at which the condition holds;
   halve the interval of grid indices between them until no grid index lies strictly between its ends.

   The interval's end at which the condition holds is the bound, so the condition holds at every c-value evaluated so
   far within the range.
5. Check the c-range between the 2 bounds of step 4 against the benchmark's c-values:

   - Cap the bound of the wider side at `2^MAX_LOG2_SIDE_RATIO` times the bound of the narrower side; the capped
     bound also lies on the grid.
   - Map the c-values of the benchmark's tuple set onto the range, and check the condition at each of them and at both
     bounds, because a capped bound may lie at a grid index that the search has not evaluated.
   - On each side where the condition fails at any of these c-values, return to step 4, which now also uses these
     c-values; return to step 4 at most `MAX_RETURNS_TO_HALVING` times.
6. Require the range to be at least `MIN_C_RANGE_WIDTH` wide, because across a narrower range the functions at the
   c-values that the benchmark samples differ too little from one another.
7. Require at least 1 negative and at least 1 positive c-value among the benchmark's c-values, so that the benchmark
   samples both sides of ``c = 0``.

   Step 5 maps a tuple's ``v`` to ``c_min + v*(c_max - c_min)``, so a tuple set meets this requirement on every capped
   c-range when 1 of its ``v`` values lies below ``1/(1 + 2^MAX_LOG2_SIDE_RATIO)`` and another lies above
   ``1 - 1/(1 + 2^MAX_LOG2_SIDE_RATIO)``.

A candidate is rejected at the first step that fails, with that step's reason, 1 of the `CALIBRATION_` constants.
"""

from dataclasses import dataclass

import numpy as np

from sunnbear._core.benchmark.mc_tuples import MCTuples
from sunnbear._core.benchmark.protocol import MCSolveSettings
from sunnbear._core.problems.core import CRange, ParamNotation, XCFun
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE

# A c-value meets the condition only if each endpoint value keeps its sign and more than this fraction of its
# magnitude at c = 0.
MIN_ENDPOINT_VALUE_RATIO = 0.1
# The grid of bounds holds this many values per doubling of abs(c): neighboring grid values differ by a factor of
# 2^(1/GRID_STEPS_PER_DOUBLING).
GRID_STEPS_PER_DOUBLING = 100
# The search first probes the c-value of this grid index on each side of c = 0.
FIRST_PROBE_GRID_INDEX = -32 * GRID_STEPS_PER_DOUBLING
# The search doubles abs(c) at most this many times on each side of c = 0.
MAX_DOUBLINGS = 128
# Step 5 returns to step 4 at most this many times before it rejects the candidate.
MAX_RETURNS_TO_HALVING = 10
# Step 5 caps the wider side of the c-range at 2^MAX_LOG2_SIDE_RATIO times the narrower side.
MAX_LOG2_SIDE_RATIO = 10
# Step 6 rejects a c-range narrower than this.
MIN_C_RANGE_WIDTH = 1e-6

# The constants below are the reasons to reject a candidate, by the step that fails:
# - step 1: f(a, 0) and f(b, 0) are not both within the limit and nonzero, with opposite signs;
CALIBRATION_NO_FINITE_SIGN_CHANGE_AT_0 = "calibration_no_finite_sign_change_at_0"
# - step 2: the condition fails at the first probe, on either side of c = 0;
CALIBRATION_FAILS_AT_FIRST_PROBE = "calibration_fails_at_first_probe"
# - step 3: the condition still holds after the last doubling of abs(c), on either side of c = 0;
CALIBRATION_NO_BOUND_FOUND = "calibration_no_bound_found"
# - step 5: the condition still fails at 1 of the benchmark's c-values or at a bound after the last return to step 4;
CALIBRATION_FAILS_AT_BENCHMARK_C_VALUES = "calibration_fails_at_benchmark_c_values"
# - step 6: the c-range is narrower than `MIN_C_RANGE_WIDTH`;
CALIBRATION_C_RANGE_TOO_NARROW = "calibration_c_range_too_narrow"
# - step 7: the benchmark's c-values all lie on 1 side of c = 0.
CALIBRATION_BENCHMARK_C_VALUES_OF_1_SIGN = "calibration_benchmark_c_values_of_1_sign"


# ==================================================================================================
#  calibrate_c_range
# ==================================================================================================
def calibrate_c_range(xc_fun: XCFun, a: float, b: float, *, mc_tuples: MCTuples) -> CRange | str:
    """Return the c-range of the candidate ``f(x, c)`` on ``[a, b]``, or the reason that calibration rejects it.

    Args:
        xc_fun: The candidate's ``f(x, c)``. A value of `xc_fun` that is not a float, or an exception that `xc_fun`
            raises, counts as a value beyond the limit, `HIGHEST_ABS_FUNCTION_VALUE`.
        a: The candidate's lower interval bound.
        b: The candidate's upper interval bound.
        mc_tuples: The tuple set whose c-values steps 5 and 7 check: the largest size of the benchmark's tuple set, of
            which every smaller size is a prefix. Step 7 accepts every capped c-range when 1 of its ``v`` values lies
            below ``1/(1 + 2^MAX_LOG2_SIDE_RATIO)`` and another lies above ``1 - 1/(1 + 2^MAX_LOG2_SIDE_RATIO)``.
    """
    try:
        # --- steps 1 to 4 -----------------------
        condition = CRangeCondition(xc_fun, a, b)
        side_searches = [CRangeSideSearch(condition, sign=-1.0), CRangeSideSearch(condition, sign=1.0)]
        for side_search in side_searches:
            side_search.probe_until_failure()
        bound_grid_indices = [side_search.halve_to_bound() for side_search in side_searches]

        # --- step 5, with its returns to step 4 -
        max_grid_index_difference = MAX_LOG2_SIDE_RATIO * GRID_STEPS_PER_DOUBLING
        n_returns = 0
        while True:
            capped_bound_grid_indices = (
                min(bound_grid_indices[0], bound_grid_indices[1] + max_grid_index_difference),
                min(bound_grid_indices[1], bound_grid_indices[0] + max_grid_index_difference),
            )
            c_range = CRange(
                c_min=side_searches[0].c_value_of_grid_index(capped_bound_grid_indices[0]),
                c_max=side_searches[1].c_value_of_grid_index(capped_bound_grid_indices[1]),
            )
            # c_values holds the c-values that the benchmark samples within this c-range; steps 5 and 7 check them.
            c_values = MCSolveSettings.map_v_onto_c_range(mc_tuples.v, c_range)
            failing_side_idxs = [
                idx
                for idx, side_search in enumerate(side_searches)
                if not side_search.is_met_at_bound_and_each(capped_bound_grid_indices[idx], c_values)
            ]
            if not failing_side_idxs:
                break
            if n_returns == MAX_RETURNS_TO_HALVING:
                raise CalibrationFailedError(CALIBRATION_FAILS_AT_BENCHMARK_C_VALUES)
            for idx in failing_side_idxs:
                bound_grid_indices[idx] = side_searches[idx].halve_to_bound()
            n_returns += 1

        # --- steps 6 and 7 ----------------------
        if c_range.c_max - c_range.c_min < MIN_C_RANGE_WIDTH:
            raise CalibrationFailedError(CALIBRATION_C_RANGE_TOO_NARROW)
        elif not (np.any(c_values < 0.0) and np.any(c_values > 0.0)):
            raise CalibrationFailedError(CALIBRATION_BENCHMARK_C_VALUES_OF_1_SIGN)
        else:
            return c_range
    except CalibrationFailedError as exc:
        return str(exc)


# ==================================================================================================
#  EndpointValueRatios & CRangeCondition
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class EndpointValueRatios:
    """`EndpointValueRatios` holds the ratios of a function's endpoint values at 1 value of ``c`` to those at ``c = 0``.

    The ratio at a bound of the interval is None if the function has no value within the limit there: if the function
    raises, or returns NaN or a value whose magnitude exceeds `HIGHEST_ABS_FUNCTION_VALUE`.

    Attributes:
        ratio_at_a: ``f(a, c)/f(a, 0)``, at the interval's lower bound.
        ratio_at_b: ``f(b, c)/f(b, 0)``, at the interval's upper bound.
    """

    ratio_at_a: float | None
    ratio_at_b: float | None


class CRangeCondition:
    """`CRangeCondition` evaluates the condition that every c-value in a c-range must meet.

    The docstring of `is_met` states the condition.
    """

    def __init__(self, xc_fun: XCFun, a: float, b: float) -> None:
        """Evaluate the endpoint values at ``c = 0``, which the condition divides by, and check them (step 1).

        Raises:
            CalibrationFailedError: If ``f(a, 0)`` and ``f(b, 0)`` are not both nonzero and at most
                `HIGHEST_ABS_FUNCTION_VALUE` in magnitude, with opposite signs.
        """
        self.xc_fun = xc_fun
        self.a = a
        self.b = b
        fa_0, fb_0 = self._value_within_limit(a, 0.0), self._value_within_limit(b, 0.0)
        if fa_0 is None or fb_0 is None or not (fa_0 < 0.0 < fb_0 or fb_0 < 0.0 < fa_0):
            raise CalibrationFailedError(CALIBRATION_NO_FINITE_SIGN_CHANGE_AT_0)
        self.fa_0, self.fb_0 = fa_0, fb_0

    def compute_endpoint_value_ratios(self, c: float) -> EndpointValueRatios:
        """Return the ratios of ``f(a, c)`` and ``f(b, c)`` to their values at ``c = 0``."""
        fa, fb = self._value_within_limit(self.a, c), self._value_within_limit(self.b, c)
        ratio_at_a = ratio_at_b = None
        if fa is not None:
            ratio_at_a = fa / self.fa_0
        if fb is not None:
            ratio_at_b = fb / self.fb_0
        return EndpointValueRatios(ratio_at_a=ratio_at_a, ratio_at_b=ratio_at_b)

    def is_met(self, c: float) -> bool:
        """Return whether the condition holds at `c`.

        The condition holds when ``abs(f(a, c))`` and ``abs(f(b, c))`` are at most `HIGHEST_ABS_FUNCTION_VALUE`, and the
        ratios of ``f(a, c)`` and ``f(b, c)`` to their values at ``c = 0`` exceed `MIN_ENDPOINT_VALUE_RATIO`.
        """
        ratios = self.compute_endpoint_value_ratios(c)
        if ratios.ratio_at_a is None or ratios.ratio_at_b is None:
            return False
        else:
            return min(ratios.ratio_at_a, ratios.ratio_at_b) > MIN_ENDPOINT_VALUE_RATIO

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _value_within_limit(self, x: float, c: float) -> float | None:
        """Return ``f(x, c)``, or ``None`` when ``f`` raises or ``abs(f(x, c))`` is not within the limit.

        The limit is `HIGHEST_ABS_FUNCTION_VALUE`, so an infinity or NaN is not within it either.

        Without numba's compilation, a formula can return a complex number where its compiled form returns NaN, e.g.
        for ``x**0.5`` at a negative ``x``; `float` raises for a complex number, so it gives ``None`` too.
        """
        try:
            value = float(self.xc_fun(x, c))
        except Exception:  # noqa: BLE001 — whatever f raises counts as a value beyond the limit
            return None
        if abs(value) <= HIGHEST_ABS_FUNCTION_VALUE:
            return value
        else:
            return None


# ==================================================================================================
#  Helpers
# ==================================================================================================
class CRangeSideSearch:
    """`CRangeSideSearch` searches the bound of the c-range on 1 side of ``c = 0``.

    It identifies each c-value on its side by ``abs(c)``, and keeps whether the condition holds at each c-value that it
    evaluated; it also keeps the grid index of each evaluated c-value that lies on the grid, for the halving of step 4.
    """

    def __init__(self, condition: CRangeCondition, *, sign: float) -> None:
        """Create the search on the side of ``c = 0`` whose c-values have the sign of `sign`, ``-1.0`` or ``1.0``."""
        self.condition = condition
        self.sign = sign
        self.is_met_by_abs_c: dict[float, bool] = {}
        self.evaluated_grid_indices: set[int] = set()

    def evaluate_and_record(self, abs_c: float) -> bool:
        """Return whether the condition holds at the c-value ``sign*abs_c``, and keep the result.

        A c-value evaluated before is not evaluated again.
        """
        if abs_c not in self.is_met_by_abs_c:
            self.is_met_by_abs_c[abs_c] = self.condition.is_met(self.sign * abs_c)
        return self.is_met_by_abs_c[abs_c]

    def evaluate_and_record_grid_index(self, grid_index: int) -> bool:
        """Return whether the condition holds at the c-value of `grid_index` on this side, and keep the result."""
        self.evaluated_grid_indices.add(grid_index)
        return self.evaluate_and_record(self.abs_c_of_grid_index(grid_index))

    def c_value_of_grid_index(self, grid_index: int) -> float:
        """Return the c-value of `grid_index` on this side of ``c = 0``."""
        return self.sign * self.abs_c_of_grid_index(grid_index)

    @staticmethod
    def abs_c_of_grid_index(grid_index: int) -> float:
        """Return the c-value ``2^(grid_index/GRID_STEPS_PER_DOUBLING)`` of `grid_index`, as a positive float.

        The value is built as `ParamNotation.POW2` builds a parameter value, so `ParamNotation.spell_value_canonically`
        spells each bound of a c-range exactly, such as ``2^-3.47``; a correctly rounded power of 2 would often differ
        in the last bit from that value, and would then not spell as a power of 2.
        """
        return ParamNotation.POW2.build_value_from_argument(grid_index / GRID_STEPS_PER_DOUBLING)

    def probe_until_failure(self) -> None:
        """Probe `FIRST_PROBE_GRID_INDEX`, then double ``abs(c)`` until the condition fails (steps 2 and 3).

        Raises:
            CalibrationFailedError: If the condition fails at the first probe, or still holds after the last doubling.
        """
        grid_index = FIRST_PROBE_GRID_INDEX
        if not self.evaluate_and_record_grid_index(grid_index):
            raise CalibrationFailedError(CALIBRATION_FAILS_AT_FIRST_PROBE)
        for _ in range(MAX_DOUBLINGS):
            grid_index += GRID_STEPS_PER_DOUBLING
            if not self.evaluate_and_record_grid_index(grid_index):
                return
        raise CalibrationFailedError(CALIBRATION_NO_BOUND_FOUND)

    def is_met_at_each(self, c_values: np.ndarray) -> bool:
        """Return whether the condition holds at each of `c_values` that lies on this side (step 5).

        Every such c-value is evaluated, also after the first failure, so that a return to step 4 finds the failing
        c-value closest to 0.
        """
        is_met_at_c_values = [self.evaluate_and_record(float(c) * self.sign) for c in c_values if c * self.sign > 0.0]
        return all(is_met_at_c_values)

    def is_met_at_bound_and_each(self, bound_grid_index: int, c_values: np.ndarray) -> bool:
        """Return whether the condition holds at the bound of `bound_grid_index` and at each of `c_values` (step 5).

        The bound is checked because a capped bound may lie at a grid index that the search has not evaluated.
        """
        is_met_at_bound = self.evaluate_and_record_grid_index(bound_grid_index)
        is_met_at_c_values = self.is_met_at_each(c_values)
        return is_met_at_bound and is_met_at_c_values

    def halve_to_bound(self) -> int:
        """Return the grid index of the bound on this side, from the c-values evaluated so far (step 4).

        The c-value closest to 0 at which the condition fails may lie off the grid, so the halving starts from the
        interval between 2 grid indices around it:

        - the largest grid index whose c-value lies closer to 0 and at which the condition holds;
        - the smallest grid index whose c-value lies no closer to 0 than that failing c-value.

        `halve_to_bound` halves the interval until no grid index lies strictly between its ends, and returns the
        interval's end at which the condition holds.

        Raises:
            CalibrationFailedError: If the condition holds at no grid index whose c-value lies closer to 0 than the
                failing c-value closest to 0. Only a c-value of the benchmark's tuple set can lie closer to 0 than the
                first probe, so the error carries the reason of step 5.
        """
        abs_c_failing = min(abs_c for abs_c, is_met in self.is_met_by_abs_c.items() if not is_met)
        # Every evaluated c-value closer to 0 than the failing c-value closest to 0 meets the condition, so the filter
        # below needs no lookup of is_met_by_abs_c.
        grid_indices_met = [
            grid_index
            for grid_index in self.evaluated_grid_indices
            if self.abs_c_of_grid_index(grid_index) < abs_c_failing
        ]
        if not grid_indices_met:
            raise CalibrationFailedError(CALIBRATION_FAILS_AT_BENCHMARK_C_VALUES)
        grid_index_met = max(grid_indices_met)
        # grid_index_failing starts at the smallest grid index whose c-value is not closer to 0 than the failing
        # c-value.
        grid_index_failing = grid_index_met + 1
        while self.abs_c_of_grid_index(grid_index_failing) < abs_c_failing:
            grid_index_failing += 1
        while grid_index_failing - grid_index_met > 1:
            grid_index_mid = (grid_index_met + grid_index_failing) // 2
            if self.evaluate_and_record_grid_index(grid_index_mid):
                grid_index_met = grid_index_mid
            else:
                grid_index_failing = grid_index_mid
        return grid_index_met


class CalibrationFailedError(ValueError):
    """`CalibrationFailedError` reports the failure of a calibration step, with that step's reason as its message."""
