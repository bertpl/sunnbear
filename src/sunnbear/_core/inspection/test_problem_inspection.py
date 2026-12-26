"""`TestProblemInspection` gathers what a reader sees of 1 calibrated test problem."""

import numpy as np

from sunnbear._core.benchmark.protocol import MCSolveSettings, compute_c_values_of_mc_tuples
from sunnbear._core.benchmark.suites.pipeline import CRangeCondition, EndpointValueRatios
from sunnbear._core.function_curve import FunctionCurveDescription, describe_function_curve
from sunnbear._core.problems.core import TestProblem
from sunnbear._core.problems.presentation import CurveShiftsPerUnitOfC, FormulaLatex

from .formula_inspection import FormulaInspection


# ==================================================================================================
#  TestProblemInspection
# ==================================================================================================
class TestProblemInspection:
    """`TestProblemInspection` gathers what a reader sees of 1 calibrated test problem.

    The inspection computes nothing itself: each fact comes from the class or function that owns its data.

    Where `curve_shifts_per_unit_of_c` is not None, the curve at each value of ``c`` in `c_values_of_mc_tuples` is the
    curve at ``c = 0``, moved by ``c`` times the shifts, as `CurveShiftsPerUnitOfC` describes.

    So 1 description of the curve at ``c = 0`` is enough to draw the curve at every value of ``c`` in
    `c_values_of_mc_tuples`, if the `x_start` and `x_end` passed to `describe_function_curve` widen the interval
    ``[a, b]`` to span from the smallest ``a - x_shift_per_unit_of_c*c`` to the largest ``b - x_shift_per_unit_of_c*c``
    over those values of ``c``.
    """

    __test__ = False  # the class name starts with "Test", and pytest must not collect it

    def __init__(self, problem: TestProblem) -> None:
        """Build the inspection of `problem`.

        Raises:
            ValueError: If the formula of `problem` has no presentation.
        """
        self._problem = problem
        self._formula_inspection = FormulaInspection(problem.formula)

    @property
    def problem(self) -> TestProblem:
        """Return the inspected test problem."""
        return self._problem

    @property
    def formula_inspection(self) -> FormulaInspection:
        """Return the inspection of the test problem's formula."""
        return self._formula_inspection

    @property
    def latex_with_values(self) -> FormulaLatex:
        """Return the formula's math with the test problem's parameter values."""
        return self._formula_inspection.latex_with_values(self._problem.id.param_values)

    @property
    def curve_shifts_per_unit_of_c(self) -> CurveShiftsPerUnitOfC | None:
        """Return how far the test problem's curve moves per unit of ``c``, or None where no shifts are declared."""
        return self._formula_inspection.compute_curve_shifts_per_unit_of_c(self._problem.id.param_values)

    @property
    def c_values_of_mc_tuples(self) -> np.ndarray:
        """Return a benchmark run's ``c`` for each tuple of the shipped Monte Carlo tuple set.

        The values come in the order in which `describe_function_curve`'s `mc_tuple_index` counts the tuples, and each
        lies within the test problem's c-range.
        """
        return compute_c_values_of_mc_tuples(self._problem)

    @property
    def xtols_of_mc_tuples(self) -> np.ndarray:
        """Return a benchmark run's `xtol` for each tuple of the shipped Monte Carlo tuple set.

        The values come in the same order as `c_values_of_mc_tuples`, so the `xtol` and the ``c`` at the same index
        belong to the same solve. They are the values of a run at `run_benchmark`'s default `n_bisection_fevals`.
        """
        return MCSolveSettings.from_test_problem_over_shipped_tuples(self._problem).xtols

    def compute_endpoint_value_ratios(self, c: float) -> EndpointValueRatios:
        """Return, for each bound of the interval, the function's value at `c` divided by its value at ``c = 0``.

        The benchmark suite pipeline sets a test problem's c-range with these ratios: at every value of ``c`` that a
        benchmark run samples, both ratios exceed the `min_endpoint_value_ratio` of `CandidateValidationSettings`. A
        ratio is None where the function has no finite value at that bound, or where the value's magnitude exceeds the
        `max_abs_endpoint_value` of `CandidateValidationSettings`.

        Args:
            c: The value of ``c``; it may lie outside the test problem's c-range.

        Raises:
            ValueError: If, at ``c = 0``, the function's value at either bound is 0, not finite or larger in magnitude
                than `max_abs_endpoint_value`, or both values have the same sign. A valid test problem never raises
                this error.
        """
        return CRangeCondition(self._problem.xc_fun, self._problem.a, self._problem.b).compute_endpoint_value_ratios(c)

    def describe_function_curve(
        self,
        *,
        c: float | None = None,
        mc_tuple_index: int | None = None,
        x_start: float | None = None,
        x_end: float | None = None,
        x_resolution: float,
    ) -> FunctionCurveDescription:
        """Return the description of the test problem's curve at 1 value of ``c``: its pieces, breaks and roots.

        Exactly 1 of `c` and `mc_tuple_index` must be given. `FunctionCurveDescription` states what the description
        guarantees. Outside the test problem's interval, which `x_start` and `x_end` may widen, f was never validated.

        Args:
            c: The value of ``c``; it may lie outside the test problem's c-range.
            mc_tuple_index: The index of a tuple of the shipped tuple set, counting from 0 in the order of
                `c_values_of_mc_tuples`; the curve is described at a benchmark run's ``c`` for that tuple.
            x_start: The start of the described x-range; by default the start of the test problem's interval.
            x_end: The end of the described x-range; by default the end of the test problem's interval.
            x_resolution: The largest distance between 2 consecutive points of a finite piece, as a fraction of the
                width of the test problem's interval; above 0 and at most 1.

        Raises:
            ValueError: If any of these holds:

                - both or neither of `c` and `mc_tuple_index` are given;
                - `mc_tuple_index` is negative or not below the length of `c_values_of_mc_tuples`; a negative index
                  does not count from the end;
                - `x_start` or `x_end` is not finite, or ``x_start >= x_end``;
                - `x_resolution` does not lie in (0, 1].
        """
        return describe_function_curve(
            self._problem,
            c=c,
            mc_tuple_index=mc_tuple_index,
            x_start=x_start,
            x_end=x_end,
            x_resolution=x_resolution,
        )
