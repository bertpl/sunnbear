"""This module compares a test problem's function with an mpmath reference."""

from collections.abc import Callable

import mpmath
import pytest

from sunnbear._core.problems.core import CandidateTestProblem


def assert_agrees_with_mpmath(
    candidate: CandidateTestProblem, *, c: float, root: float, reference: Callable[[mpmath.mpf], mpmath.mpf]
) -> None:
    """Assert that the candidate's function at `c` agrees with `reference` within a relative tolerance of 1e-12 at the
    bounds, halfway to the root, and at ``10^-9`` of the interval's width on each side of the root."""
    a, b = candidate.a, candidate.b
    distance = 1e-9 * (b - a)
    for x in (a, 0.5 * (a + root), root - distance, root + distance, 0.5 * (root + b), b):
        # The reference runs at 600 digits for `DoubleExponential`: next to its root at -600, both of its terms
        # exp(exp(.)) differ from 1 by less than 10^-250, so their difference needs far more than 250 digits.
        with mpmath.workdps(600):
            expected = float(reference(mpmath.mpf(x)))
        assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), x
