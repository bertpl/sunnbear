"""This module compares a test problem's function with an mpmath reference.

- `MpmathComparisonSpec` holds the data for comparing 1 formula at its own test problems.
- `assert_agrees_with_mpmath` serves the tests that compare a formula at parameter values chosen by hand.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import mpmath
import pytest

from sunnbear._core.problems.core import CandidateTestProblem

type _Tolerance = float | Callable[[CandidateTestProblem, float, float, float], float]


# ==================================================================================================
#  MpmathComparisonSpec
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class MpmathComparisonSpec:
    """A spec holds the data for comparing 1 formula with mpmath, and finds where the 2 disagree.

    A disagreement is a difference that exceeds the larger of the relative and the absolute tolerance. A tolerance that
    is a function gets the test problem, ``x``, ``c`` and mpmath's value.

    Attributes:
        formula_number: The formula's number, as `FormulaRegistry.formula_from_number` takes it.
        mpmath_function: The same formula, computed by mpmath from ``x``, ``c`` and the parameter values. The
            function sets mpmath's number of digits itself, and returns None where there is nothing to compare.
        c_values: The values of ``c`` to compare at, or a function that gives them for a test problem.
        x_values_at_each_c: The x-values to compare at for each value of ``c``, or a function that gives them for a test
            problem and a value of ``c``.
        rel_tolerance: The largest difference that is allowed, relative to mpmath's value.
        abs_tolerance: The largest absolute difference that is allowed.
        takes_every_test_problem: Whether `test_formula_agrees_with_mpmath` compares all test problems of the formula,
            or only the first, the middle and the last of each recipe.
    """

    formula_number: tuple[int, ...]
    mpmath_function: Callable[..., mpmath.mpf | None]
    c_values: tuple[float, ...] | Callable[[CandidateTestProblem], tuple[float, ...]]
    x_values_at_each_c: tuple[float, ...] | Callable[[CandidateTestProblem, float], tuple[float, ...]]
    rel_tolerance: _Tolerance = 0.0
    abs_tolerance: _Tolerance = 0.0
    takes_every_test_problem: bool = False

    def find_disagreements(self, test_problem: CandidateTestProblem) -> list[tuple[float, float]]:
        """Return each pair ``(x, c)`` at which the test problem's function and mpmath disagree."""
        disagreements = []
        for c in self._value_of(self.c_values, test_problem):
            for x in self._value_of(self.x_values_at_each_c, test_problem, c):
                mpmath_value = self.mpmath_function(x, c, *test_problem.id.param_values)
                if mpmath_value is not None:
                    expected = float(mpmath_value)
                    rel_tolerance = self._value_of(self.rel_tolerance, test_problem, x, c, expected)
                    abs_tolerance = self._value_of(self.abs_tolerance, test_problem, x, c, expected)
                    if test_problem.xc_fun(x, c) != pytest.approx(expected, rel=rel_tolerance, abs=abs_tolerance):
                        disagreements.append((x, c))
        return disagreements

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _value_of(field: Any, *args: Any) -> Any:
        """Return the value of a field, or what it returns for `args` if it is a function."""
        if callable(field):
            return field(*args)
        else:
            return field


# ==================================================================================================
#  x-values for `MpmathComparisonSpec.x_values_at_each_c`
# ==================================================================================================
def x_values_at_fractions_from_a_to_b(
    *fractions: float,
) -> Callable[[CandidateTestProblem, float], tuple[float, ...]]:
    """Return a function that gives the x-value ``a + fraction * (b - a)`` for each of the fractions."""

    def x_values(test_problem: CandidateTestProblem, _c: float) -> tuple[float, ...]:
        a, b = test_problem.a, test_problem.b
        return tuple(a + fraction * (b - a) for fraction in fractions)

    return x_values


def x_values_from_bounds_to_root(
    root_of: Callable[[CandidateTestProblem, float], float],
    *,
    x_values_close_to_root: Callable[[CandidateTestProblem, float], tuple[float, float]],
) -> Callable[[CandidateTestProblem, float], tuple[float, ...]]:
    """Return a function that gives both bounds, the x-value halfway from each bound to the root, and 2 x-values close
    to the root.

    Args:
        root_of: Gives the root of a test problem at a value of ``c``.
        x_values_close_to_root: Gives the 2 x-values close to the root, from the test problem and the root.
    """

    def x_values(test_problem: CandidateTestProblem, c: float) -> tuple[float, ...]:
        a, b, root = test_problem.a, test_problem.b, root_of(test_problem, c)
        return a, 0.5 * (a + root), *x_values_close_to_root(test_problem, root), 0.5 * (root + b), b

    return x_values


def x_values_close_to_root_at_fraction_of_width(
    fraction: float,
) -> Callable[[CandidateTestProblem, float], tuple[float, float]]:
    """Return a function that gives the 2 x-values at a fraction of the interval's width from the root, for
    `x_values_from_bounds_to_root`."""

    def x_values(test_problem: CandidateTestProblem, root: float) -> tuple[float, float]:
        distance = fraction * (test_problem.b - test_problem.a)
        return root - distance, root + distance

    return x_values


# ==================================================================================================
#  Comparison at parameter values chosen by hand
# ==================================================================================================
def assert_agrees_with_mpmath(
    candidate: CandidateTestProblem, *, c: float, root: float, reference: Callable[[mpmath.mpf], mpmath.mpf]
) -> None:
    """Assert that the candidate's function at `c` agrees with `reference` within a relative tolerance of 1e-12 at the
    bounds, halfway to the root, and at ``10^-9`` of the interval's width on each side of the root."""
    x_values = x_values_from_bounds_to_root(
        lambda _candidate, _c: root, x_values_close_to_root=x_values_close_to_root_at_fraction_of_width(1e-9)
    )
    for x in x_values(candidate, c):
        # The reference runs at 600 digits for `DoubleExponential`: next to its root at -600, both of its terms
        # exp(exp(.)) differ from 1 by less than 10^-250, so their difference needs far more than 250 digits.
        with mpmath.workdps(600):
            expected = float(reference(mpmath.mpf(x)))
        assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), x
