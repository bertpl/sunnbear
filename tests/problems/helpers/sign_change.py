"""This module checks that a test problem's function changes sign next to its roots."""

import math
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from sunnbear._core.problems.core import CandidateTestProblem


# ==================================================================================================
#  RootToCheck
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class RootToCheck:
    """A `RootToCheck` holds what is expected of a test problem's function at 1 of its roots.

    Attributes:
        x: The root.
        sign_right_of_root: The sign of the function right of the root, 1.0 or -1.0, where it has the opposite sign left
            of the root. None only asks for opposite signs on the 2 sides.
        requires_zero_value: Whether the function has to be exactly 0 at the root.
    """

    x: float
    sign_right_of_root: float | None
    requires_zero_value: bool = False


# ==================================================================================================
#  SignChangeSpec
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class SignChangeSpec:
    """A spec holds the data for checking the sign of 1 formula next to its roots, and finds where the sign is wrong.

    Attributes:
        formula_number: The formula's number, as `FormulaRegistry.formula_from_number` takes it.
        c_values: The values of ``c`` to check at, or a function that gives them for a test problem.
        roots_to_check: Gives the roots to check for a test problem and a value of ``c``.
        x_value_pairs_around_root: Gives pairs of x-values for a test problem and a root: 1 x-value left of the root,
        and     1 right of it.
        is_checked: Whether a test problem is checked. Without this function, all test problems are.
    """

    formula_number: tuple[int, ...]
    c_values: tuple[float, ...] | Callable[[CandidateTestProblem], tuple[float, ...]]
    roots_to_check: Callable[[CandidateTestProblem, float], Iterable[RootToCheck]]
    x_value_pairs_around_root: Callable[[CandidateTestProblem, RootToCheck], Iterable[tuple[float, float]]]
    is_checked: Callable[[CandidateTestProblem], bool] = lambda _test_problem: True

    def find_sign_errors(self, test_problem: CandidateTestProblem) -> list[tuple[float, float]]:
        """Return each pair ``(x, c)`` at which the function's sign is wrong, or at which it has to be 0 but isn't.

        Where the 2 signs only have to be opposite but aren't, the result holds both x-values.

        Raises:
            ValueError: If there is no root to check at a value of ``c``, because the test problem would otherwise look
                as if it had passed.
        """
        if callable(self.c_values):
            c_values = self.c_values(test_problem)
        else:
            c_values = self.c_values

        errors = []
        for c in c_values:
            roots = tuple(self.roots_to_check(test_problem, c))
            if not roots:
                raise ValueError(f"{test_problem.id} has no root to check at c={c}.")
            for root in roots:
                errors += [(x, c) for x in self._x_values_with_sign_error(test_problem, root, c)]
        return errors

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _x_values_with_sign_error(self, test_problem: CandidateTestProblem, root: RootToCheck, c: float) -> list[float]:
        """Return the x-values at and around 1 root at which the function doesn't have the value or sign that is
        expected."""
        x_values = []
        if root.requires_zero_value and test_problem.xc_fun(root.x, c) != 0.0:
            x_values.append(root.x)
        for x_left, x_right in self.x_value_pairs_around_root(test_problem, root):
            value_left, value_right = test_problem.xc_fun(x_left, c), test_problem.xc_fun(x_right, c)
            if root.sign_right_of_root is None:
                if not min(value_left, value_right) < 0.0 < max(value_left, value_right):
                    x_values += [x_left, x_right]
            else:
                # `not` makes a NaN count as a wrong sign
                if not value_left * root.sign_right_of_root < 0.0:
                    x_values.append(x_left)
                if not value_right * root.sign_right_of_root > 0.0:
                    x_values.append(x_right)
        return x_values


# ==================================================================================================
#  x-values for `SignChangeSpec.x_value_pairs_around_root`
# ==================================================================================================
def x_value_pairs_at_ulps_from_root(
    n_ulps: int,
) -> Callable[[CandidateTestProblem, RootToCheck], tuple[tuple[float, float], ...]]:
    """Return a function that gives 1 pair: the x-values at `n_ulps` times ``math.ulp(root)`` left and right of the
    root.

    Just below a power of 2, the floats lie half an ulp of that power apart, so the x-value left of such a root is more
    than `n_ulps` floats away. `x_value_pairs_at_floats_from_root` counts floats instead.
    """

    def x_value_pairs(_test_problem: CandidateTestProblem, root: RootToCheck) -> tuple[tuple[float, float], ...]:
        distance = n_ulps * math.ulp(root.x)
        return ((root.x - distance, root.x + distance),)

    return x_value_pairs


def x_value_pairs_at_floats_from_root(
    n_floats: int,
) -> Callable[[CandidateTestProblem, RootToCheck], tuple[tuple[float, float], ...]]:
    """Return a function that gives 1 pair: the x-values that are `n_floats` floats left and right of the root."""

    def x_value_pairs(_test_problem: CandidateTestProblem, root: RootToCheck) -> tuple[tuple[float, float], ...]:
        x_left = math.nextafter(root.x, -math.inf, steps=n_floats)
        x_right = math.nextafter(root.x, math.inf, steps=n_floats)
        return ((x_left, x_right),)

    return x_value_pairs


def x_value_pairs_at_fraction_of_width_from_root(
    fraction: float = 2.0**-44, *, min_ulps: int = 0
) -> Callable[[CandidateTestProblem, RootToCheck], tuple[tuple[float, float], ...]]:
    """Return a function that gives 1 pair: the x-values at a fraction of the interval's width left and right of the
    root, or at `min_ulps` ulps of the root if that is further.

    The default fraction is 1/16 of the width to which bisection's 40 evaluations narrow the interval.
    """

    def x_value_pairs(test_problem: CandidateTestProblem, root: RootToCheck) -> tuple[tuple[float, float], ...]:
        distance = max((test_problem.b - test_problem.a) * fraction, min_ulps * math.ulp(root.x))
        return ((root.x - distance, root.x + distance),)

    return x_value_pairs
