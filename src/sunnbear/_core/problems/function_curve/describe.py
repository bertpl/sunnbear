"""`describe_function_curve` describes a test problem's curve at 1 value of c: its pieces, breaks and roots."""

from sunnbear._core.problems.core import TestProblem

from .description import FunctionCurveDescription


def describe_function_curve(problem: TestProblem, *, c: float, x_resolution: float) -> FunctionCurveDescription:
    """Return the description of `problem`'s curve at `c` over its interval: its pieces, breaks and roots.

    The result meets the guarantees that `FunctionCurveDescription` checks, among them:

    - its pieces cover the interval;
    - 2 consecutive points of a finite piece lie at most `x_resolution` apart, as a fraction of the interval's width.

    A stretch where f raises an exception or has no finite value becomes a non-finite piece. The same call gives the
    same result on the same machine and package versions.

    `describe_function_curve` does not search for breaks, so the result holds none. A pole or a jump of f then lies
    between 2 consecutive points of a finite piece, and a plot that joins those 2 points with a line draws that line
    across the pole or the jump.

    Where f changes sign across such a pole or jump, the result's `roots` holds a root there, because a bracketing
    solver converges to that sign change as it does to a root.

    Where the points lie is not part of the result's guarantees: a caller must not assume that they are evenly spaced.

    Args:
        problem: The test problem whose curve is described.
        c: The value of ``c``; it may lie outside the test problem's c-range.
        x_resolution: The largest distance between 2 consecutive points of a finite piece, as a fraction of the width
            of the test problem's interval; above 0 and at most 1.

    Raises:
        ValueError: If `x_resolution` does not lie in (0, 1].
    """
    return FunctionCurveDescription.from_x_fun(
        problem.build_x_fun(c), a=problem.a, b=problem.b, c=c, x_resolution=x_resolution
    )
