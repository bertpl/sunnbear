"""`describe_function_curve` describes a test problem's curve at 1 value of c: its pieces, breaks and roots."""

from sunnbear._core.benchmark.protocol import compute_c_of_mc_tuple
from sunnbear._core.problems.core import TestProblem

from .description import FunctionCurveDescription


def describe_function_curve(
    problem: TestProblem, *, c: float | None = None, mc_tuple_index: int | None = None, x_resolution: float
) -> FunctionCurveDescription:
    """Return the description of `problem`'s curve at 1 value of ``c`` over its interval: its pieces, breaks and roots.

    The value of ``c`` is named in 1 of 2 ways, and exactly 1 of `c` and `mc_tuple_index` must be given:

    - `c` gives the value itself;
    - `mc_tuple_index` names a tuple of the shipped Monte Carlo tuple set, and the curve is described at a benchmark
      run's ``c`` for that tuple: the exact float at which the run evaluates f when it solves that tuple.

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
        mc_tuple_index: The index of a tuple of the shipped tuple set. That set comes in several sizes, and the
            tuples of each size are the first tuples of the next size, so the index names the same tuple at every
            size; it counts from 0 in the order of the tuples of the largest size. The ``c`` of that tuple lies within
            the test problem's c-range and is the result's `c`.
        x_resolution: The largest distance between 2 consecutive points of a finite piece, as a fraction of the width
            of the test problem's interval; above 0 and at most 1.

    Raises:
        ValueError: If any of these holds:

            - both or neither of `c` and `mc_tuple_index` are given;
            - `mc_tuple_index` is negative or not below the largest size of the shipped tuple set; a negative index
              does not count from the end;
            - `x_resolution` does not lie in (0, 1].
    """
    if c is not None and mc_tuple_index is None:
        c_value = c
    elif c is None and mc_tuple_index is not None:
        c_value = compute_c_of_mc_tuple(c_range=problem.c_range, mc_tuple_index=mc_tuple_index)
    else:
        raise ValueError("Give exactly 1 of c and mc_tuple_index.")
    return FunctionCurveDescription.from_x_fun(
        problem.build_x_fun(c_value), a=problem.a, b=problem.b, c=c_value, x_resolution=x_resolution
    )
