"""`describe_function_curve` describes a test problem's curve at 1 value of c: its pieces, breaks and roots."""

from sunnbear._core.benchmark.protocol import compute_c_of_mc_tuple
from sunnbear._core.problems.core import TestProblem

from .description import FunctionCurveDescription


def describe_function_curve(
    problem: TestProblem,
    *,
    c: float | None = None,
    mc_tuple_index: int | None = None,
    x_start: float | None = None,
    x_end: float | None = None,
    x_resolution: float,
) -> FunctionCurveDescription:
    """Return the description of `problem`'s curve at 1 value of ``c``: its pieces, breaks and roots.

    The value of ``c`` is named in 1 of 2 ways, and exactly 1 of `c` and `mc_tuple_index` must be given:

    - `c` gives the value itself;
    - `mc_tuple_index` names a tuple of the shipped Monte Carlo tuple set, and the curve is described at a benchmark
      run's ``c`` for that tuple: the exact value of ``c`` with which the run evaluates f in its solve for that tuple.

    The curve is described over the described x-range, from `x_start` to `x_end`, which by default is the test
    problem's interval. Outside the interval, the pipeline never validated f.

    The result meets the guarantees that `FunctionCurveDescription` checks, among them:

    - its pieces cover the described x-range;
    - 2 consecutive points of a finite piece lie at most `x_resolution` apart, as a fraction of the interval's width,
      whatever the width of the described x-range; a wide described x-range with a small `x_resolution` therefore
      takes many evaluations of f.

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
        mc_tuple_index: The index of a tuple of the shipped tuple set, counting from 0 in the order of the tuples of
            its largest size in `MCTuplesSize`; each size holds the first tuples of the next, so the index names the
            same tuple at every size. The tuple's ``c`` lies within `problem`'s c-range.
        x_start: The start of the described x-range; by default the start of the test problem's interval.
        x_end: The end of the described x-range; by default the end of the test problem's interval.
        x_resolution: The largest distance between 2 consecutive points of a finite piece, as a fraction of the width
            of the test problem's interval; above 0 and at most 1.

    Raises:
        ValueError: If any of these holds:

            - both or neither of `c` and `mc_tuple_index` are given;
            - `mc_tuple_index` is negative or not below the largest size of the shipped tuple set; a negative index
              does not count from the end;
            - `x_start` and `x_end` are not finite with ``x_start < x_end``;
            - `x_resolution` does not lie in (0, 1].
    """
    if c is not None and mc_tuple_index is None:
        c_value = c
    elif c is None and mc_tuple_index is not None:
        c_value = compute_c_of_mc_tuple(c_range=problem.c_range, mc_tuple_index=mc_tuple_index)
    else:
        raise ValueError("Give exactly 1 of c and mc_tuple_index.")
    return FunctionCurveDescription.from_x_fun(
        problem.build_x_fun(c_value),
        a=problem.a,
        b=problem.b,
        c=c_value,
        x_start=problem.a if x_start is None else x_start,
        x_end=problem.b if x_end is None else x_end,
        x_resolution=x_resolution,
    )
