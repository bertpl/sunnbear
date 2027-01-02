"""This module gives the x-values for checking that the densities and the CDFs with bounded support are finite."""

import math
from collections.abc import Iterator

from sunnbear._core.problems.core import CandidateTestProblem


def x_and_c_values_around_interval(problem: CandidateTestProblem) -> Iterator[tuple[float, float]]:
    """Yield x-values for ``c = 0``, and for a ``c`` that shifts x and a ``c`` that stretches it.

    The x-values include both ends of each support: 0 and 1, or ``-pi`` and ``pi``. Only the upper end ``n`` of the
    Irwin-Hall distribution is not always among them.
    """
    a, b = problem.a, problem.b
    for c in (-0.5 * (b - a), 0.0, 0.5 * (b - a)):
        for x in (0.0, c, a, b, 1.0, math.pi, -math.pi, a - 1.0, b + 1.0, 1e3 * (b + 1.0), -1e300, 1e300):
            yield x, c
