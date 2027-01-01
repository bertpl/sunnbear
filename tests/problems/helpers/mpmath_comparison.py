"""This module compares a test problem's function with an mpmath reference.

- `MpmathComparisonSpec` holds the data for comparing 1 formula at its fixed test problems. It computes mpmath's values,
  and compares the formula with them.
- `MpmathValue` is 1 value that mpmath computes for such a comparison.
- `assert_agrees_with_mpmath` serves the tests that compare a formula at parameter values chosen by hand.
"""

import functools
import hashlib
import inspect
import types
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Any, NamedTuple

import mpmath
import pytest

from sunnbear._core.problems.core import CandidateTestProblem

type _Tolerance = float | Callable[[CandidateTestProblem, float, float, float], float]


# ==================================================================================================
#  MpmathValue
# ==================================================================================================
class MpmathValue(NamedTuple):
    """`MpmathValue` is mpmath's value of a formula at ``x`` and ``c``, for the parameter values of 1 test problem.

    Attributes:
        value: mpmath's value, rounded to float64, or None where the formula is not compared, such as outside the
            support of a probability density.
    """

    x: float
    c: float
    value: float | None


# ==================================================================================================
#  MpmathComparisonSpec
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class MpmathComparisonSpec:
    """A spec holds the data for comparing 1 formula with mpmath, and finds where the 2 disagree.

    Computing mpmath's values (`compute_mpmath_values`) takes nearly all of the time of a comparison, so computing
    them is a separate step from comparing the formula with them (`find_disagreements`).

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
    """

    formula_number: tuple[int, ...]
    mpmath_function: Callable[..., mpmath.mpf | None]
    c_values: tuple[float, ...] | Callable[[CandidateTestProblem], tuple[float, ...]]
    x_values_at_each_c: tuple[float, ...] | Callable[[CandidateTestProblem, float], tuple[float, ...]]
    rel_tolerance: _Tolerance = 0.0
    abs_tolerance: _Tolerance = 0.0

    def mpmath_function_hash(self) -> str:
        """Return the SHA-256 hash of the code of `mpmath_function`.

        The hash covers:

        - the source of the function, comments included;
        - the bound arguments of a `functools.partial`;
        - the closure variables of a nested function.

        The hash doesn't cover:

        - the code of other functions that the function calls;
        - the module-level constants that the function reads;
        - the version of mpmath.
        """
        return hashlib.sha256(self._describe_for_hash(self.mpmath_function).encode()).hexdigest()

    def x_and_c_values(self, test_problem: CandidateTestProblem) -> tuple[tuple[float, float], ...]:
        """Return each pair ``(x, c)`` to compare at."""
        return tuple(
            (x, c)
            for c in self._value_of(self.c_values, test_problem)
            for x in self._value_of(self.x_values_at_each_c, test_problem, c)
        )

    def compute_mpmath_values(self, test_problem: CandidateTestProblem) -> tuple[MpmathValue, ...]:
        """Compute mpmath's value at each pair of `x_and_c_values`."""
        mpmath_values = []
        for x, c in self.x_and_c_values(test_problem):
            value = self.mpmath_function(x, c, *test_problem.id.param_values)
            mpmath_values.append(MpmathValue(x, c, None if value is None else float(value)))
        return tuple(mpmath_values)

    def find_disagreements(
        self, test_problem: CandidateTestProblem, mpmath_values: Iterable[MpmathValue]
    ) -> list[tuple[float, float]]:
        """Return each pair ``(x, c)`` at which the test problem's function and the given mpmath value disagree."""
        disagreements = []
        for x, c, expected in mpmath_values:
            if expected is not None:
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

    @classmethod
    def _describe_for_hash(cls, value: Any) -> str:
        """Return a text that describes a function, or a value that a function holds, for `mpmath_function_hash`.

        The text is the same for every version of Python and mpmath, and on every platform.
        """
        if isinstance(value, functools.partial):
            parts = [value.func, *value.args, *(part for item in sorted(value.keywords.items()) for part in item)]
            return f"partial of {[cls._describe_for_hash(part) for part in parts]}"
        elif isinstance(value, types.FunctionType):
            outer_values = [cell.cell_contents for cell in value.__closure__ or ()]
            return f"{inspect.getsource(value)} with {[cls._describe_for_hash(part) for part in outer_values]}"
        elif isinstance(value, types.MethodType):
            # mpmath's functions are methods of the object `mpmath.mp`. Before version 1.4, many of them have the same
            # `__name__`, so this branch returns the name under which mpmath exports the function.
            return min(name for name, exported_object in vars(mpmath).items() if exported_object is value)
        else:
            return repr(value)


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
