"""This module checks that a test problem's function is finite at the x-values where it could fail to be."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from sunnbear._core.problems.core import CandidateTestProblem
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE


@dataclass(frozen=True, kw_only=True)
class FiniteValuesSpec:
    """A spec holds the x-values at which 1 formula could return infinity or NaN, and finds those at which the formula
    does so, or at which ``abs(f)`` exceeds `highest_abs_value`.

    Such an x-value is, for example, a pole or an end of the function's domain. Candidate validation can miss an
    infinite or NaN value, because validation evaluates a function at some x-values only, and the function can have such
    a value at a single float.

    Attributes:
        formula_number: The formula's number, as `FormulaRegistry.formula_from_number` takes it.
        x_and_c_values: Gives the pairs ``(x, c)`` to check for a test problem. It gives none for a test problem without
            such an x-value.
        highest_abs_value: The largest ``abs(f)`` that the formula may have at a checked pair ``(x, c)``.
    """

    formula_number: tuple[int, ...]
    x_and_c_values: Callable[[CandidateTestProblem], Iterable[tuple[float, float]]]
    highest_abs_value: float = HIGHEST_ABS_FUNCTION_VALUE

    def find_values_beyond_limit(self, test_problem: CandidateTestProblem) -> list[tuple[float, float]]:
        """Return each pair ``(x, c)`` at which ``abs(f)`` is not at most `highest_abs_value`.

        These include the pairs at which the function is infinite or NaN, or raises an error.
        """
        return [
            (x, c) for x, c in self.x_and_c_values(test_problem) if not self._is_value_within_limit(test_problem, x, c)
        ]

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _is_value_within_limit(self, test_problem: CandidateTestProblem, x: float, c: float) -> bool:
        """Return whether ``abs(f)`` is at most `highest_abs_value` at 1 pair ``(x, c)``."""
        try:
            value = test_problem.xc_fun(x, c)
        except (ArithmeticError, ValueError):
            # plain Python raises these errors where compiled code returns infinity or NaN
            return False
        else:
            # a NaN makes the comparison False
            return abs(value) <= self.highest_abs_value
