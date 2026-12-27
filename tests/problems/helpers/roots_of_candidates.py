"""This module finds the roots of a candidate test problem, for tests of the number of roots and of the sign of ``f``
at the floats next to a root."""

import math
from collections.abc import Iterable
from itertools import pairwise

from sunnbear._core.problems.core import CandidateTestProblem


def grid_steps_with_root(
    candidate: CandidateTestProblem, grid: Iterable[float], *, c: float
) -> list[tuple[float, float]]:
    """Return each pair of neighboring x-values of `grid` where ``f`` is positive at exactly 1 of the 2.

    The result holds 1 pair per root if no 2 roots lie between 2 neighboring x-values.
    """
    return [
        (left, right)
        for left, right in pairwise(float(x) for x in grid)
        if (candidate.xc_fun(left, c) > 0.0) != (candidate.xc_fun(right, c) > 0.0)
    ]


def floats_next_to_root(candidate: CandidateTestProblem, left: float, right: float, *, c: float) -> tuple[float, float]:
    """Return the 2 adjacent floats where ``f`` is positive at exactly 1 of the 2.

    Bisection finds them between `left` and `right`, where ``f`` is also positive at exactly 1 of the 2. One of the 2
    floats can be the exact root, at which ``f`` is 0.
    """
    is_positive_on_left = candidate.xc_fun(left, c) > 0.0
    while math.nextafter(left, math.inf) < right:
        middle = 0.5 * (left + right)
        if (candidate.xc_fun(middle, c) > 0.0) == is_positive_on_left:
            left = middle
        else:
            right = middle
    return left, right
