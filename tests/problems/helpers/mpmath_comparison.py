"""This module compares a test problem's function with an mpmath reference.

- `MpmathComparisonSpec` holds the data for comparing 1 formula at its fixed test problems. It computes mpmath's values,
  and checks that the formula's error stays within the limit of `FORMULA_DESIGN.md`.
- `MpmathValue` holds mpmath's 2 values at 1 pair ``(x, c)`` of such a comparison, and gives the limit of the error.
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

from sunnbear._core.benchmark import DEFAULT_N_BISECTION_FEVALS, compute_xtol_range
from sunnbear._core.problems.core import CandidateTestProblem, CRange

from .c_range import c_range_or_rejection_reason


# ==================================================================================================
#  MpmathValue
# ==================================================================================================
class MpmathValue(NamedTuple):
    """`MpmathValue` holds mpmath's values of a formula at ``x`` and at a distance ``dx`` from it, for 1 ``c`` and 1
    test problem.

    Attributes:
        value: mpmath's value, rounded to float64, or None where the formula is not compared, such as outside the
            support of a probability density.
        value_at_distance_dx: mpmath's value at ``x + dx``, or at ``x - dx`` where ``x + dx`` lies above the interval,
            rounded to float64. ``dx`` is the smallest ``xtol`` with which the benchmark solves the test problem. The
            attribute is None where `value` is None.
    """

    x: float
    c: float
    value: float | None
    value_at_distance_dx: float | None

    @property
    def allowed_abs_error(self) -> float:
        """Return the largest absolute error that `FORMULA_DESIGN.md` allows a formula at this pair ``(x, c)``, where
        `value` is not None.

        The limit includes the change of the exact function from ``x`` to the point at distance ``dx``, the smallest
        ``xtol`` of the benchmark. A formula rounds intermediate values, such as ``x - r`` for a root ``r``, and this
        rounding has about the effect of a small change of ``x``.

        A solver finds a root only to within ``xtol``, so an error is acceptable if a change of ``x`` by at most ``dx``
        has the same effect.
        """
        return max(1e-10 * abs(self.value), abs(self.value_at_distance_dx - self.value))


# ==================================================================================================
#  MpmathComparisonSpec
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class MpmathComparisonSpec:
    """A spec holds the data for comparing 1 formula with mpmath, and finds where the 2 disagree.

    Computing mpmath's values (`compute_mpmath_values`) takes nearly all of the time of a comparison, so computing
    them is a separate step from comparing the formula with them (`find_disagreements`).

    By default, the comparison covers ``c = 0`` and both ends of the test problem's c-range. It covers only x-values in
    the interval ``[a, b]``, because a solver evaluates the formula nowhere else.

    The formula and mpmath disagree where the formula's error exceeds the limit of `FORMULA_DESIGN.md`, which is the
    same for every formula.

    Attributes:
        formula_number: The formula's number, as `FormulaRegistry.formula_from_number` takes it.
        mpmath_function: The same formula, computed by mpmath from ``x``, ``c`` and the parameter values. The
            function sets mpmath's number of digits itself, and returns None where there is nothing to compare.
        x_values_at_each_c: The x-values to compare at for each value of ``c``, or a function that gives them for a test
            problem and a value of ``c``. The x-values outside the interval ``[a, b]`` are left out.
        is_compared_at_c_0_only: Whether the comparison covers only ``c = 0``, and not the ends of the c-range. An
            `mpmath_function` that ignores ``c`` needs the value True. A spec can also take True where ``c`` only shifts
            ``x``, because other tests cover the shifts of every formula.
    """

    formula_number: tuple[int, ...]
    mpmath_function: Callable[..., mpmath.mpf | None]
    x_values_at_each_c: tuple[float, ...] | Callable[[CandidateTestProblem, float], tuple[float, ...]]
    is_compared_at_c_0_only: bool = False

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

    def compute_c_values(self, test_problem: CandidateTestProblem) -> tuple[float, ...]:
        """Compute the values of ``c`` to compare at: 0, and both ends of the c-range.

        The result holds 0 alone if `is_compared_at_c_0_only` is True, or if calibration rejects the test problem, which
        then has no c-range.

        Computing the c-ranges of all fixed test problems takes several minutes without JIT.
        """
        if self.is_compared_at_c_0_only:
            return (0.0,)
        c_range = c_range_or_rejection_reason(test_problem)
        if isinstance(c_range, CRange):
            return 0.0, c_range.c_min, c_range.c_max
        else:
            return (0.0,)

    def x_and_c_values(
        self, test_problem: CandidateTestProblem, c_values: Iterable[float]
    ) -> tuple[tuple[float, float], ...]:
        """Return each pair ``(x, c)`` to compare at, for these values of ``c``."""
        x_and_c_values = []
        for c in c_values:
            if callable(self.x_values_at_each_c):
                x_values = self.x_values_at_each_c(test_problem, c)
            else:
                x_values = self.x_values_at_each_c
            x_and_c_values += [(x, c) for x in x_values if test_problem.a <= x <= test_problem.b]
        return tuple(x_and_c_values)

    def compute_mpmath_values(
        self, test_problem: CandidateTestProblem, c_values: Iterable[float] | None = None
    ) -> tuple[MpmathValue, ...]:
        """Compute mpmath's values at each pair of `x_and_c_values`.

        Args:
            test_problem: The test problem.
            c_values: The values of ``c``, by default those of `compute_c_values`. They are used even if
                `is_compared_at_c_0_only` is True, so an `mpmath_function` that ignores ``c`` allows only ``c = 0``.
        """
        if c_values is None:
            c_values = self.compute_c_values(test_problem)
        a, b, param_values = test_problem.a, test_problem.b, test_problem.id.param_values
        dx, _ = compute_xtol_range(a=a, b=b, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)
        mpmath_values = []
        for x, c in self.x_and_c_values(test_problem, c_values):
            value = self.mpmath_function(x, c, *param_values)
            if value is None:
                mpmath_values.append(MpmathValue(x, c, None, None))
            else:
                if x + dx <= b:
                    value_at_distance_dx = self.mpmath_function(x + dx, c, *param_values)
                else:
                    value_at_distance_dx = self.mpmath_function(x - dx, c, *param_values)
                mpmath_values.append(MpmathValue(x, c, float(value), float(value_at_distance_dx)))
        return tuple(mpmath_values)

    def find_disagreements(
        self, test_problem: CandidateTestProblem, mpmath_values: Iterable[MpmathValue]
    ) -> list[tuple[float, float]]:
        """Return each pair ``(x, c)`` at which the test problem's function and the given mpmath value disagree."""
        disagreements = []
        for mpmath_value in mpmath_values:
            x, c, value, _ = mpmath_value
            if value is not None:
                abs_error = abs(test_problem.xc_fun(x, c) - value)
                # the comparison is written with `not`, so that a NaN from the formula counts as a disagreement
                if not abs_error <= mpmath_value.allowed_abs_error:
                    disagreements.append((x, c))
        return disagreements

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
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
        # without `min`, rounding could put the x-value of the fraction 1 above b
        return tuple(min(a + fraction * (b - a), b) for fraction in fractions)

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
