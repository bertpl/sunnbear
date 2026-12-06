"""`describe_function_curve` describes a test problem's curve at 1 value of c, as pieces and the breaks between them."""

import math

from sunnbear._core.problems.core import TestProblem
from sunnbear._core.utils.even_grid import evaluate_on_even_grid

from .description import FunctionCurveDescription


def describe_function_curve(problem: TestProblem, *, c: float, x_resolution: float) -> FunctionCurveDescription:
    """Return the description of `problem`'s curve at `c` over its interval: its pieces and the breaks between them.

    The result holds the guarantees that `FunctionCurveDescription` checks: among them, its pieces cover the interval,
    2 consecutive points of a finite piece lie at most `x_resolution` apart, and a stretch where f raises or has no
    finite value is a non-finite piece. The same call gives the same result on the same machine and package versions.

    `describe_function_curve` does not search for breaks, so the result holds none, and a pole or a jump lies between 2
    consecutive points of a finite piece. Where the points lie is not part of the result's guarantees: a caller assumes
    no even spacing.

    Args:
        problem: The test problem whose curve is described.
        c: The value of ``c``; it may lie outside the test problem's c-range.
        x_resolution: The largest distance between 2 consecutive points of a finite piece, as a share of the width of
            the test problem's interval; above 0 and at most 1.

    Raises:
        ValueError: If `x_resolution` does not lie in (0, 1].
    """
    if not 0.0 < x_resolution <= 1.0:
        raise ValueError(f"x_resolution must lie in (0, 1] (got {x_resolution}).")
    else:
        grid_x, grid_y = evaluate_on_even_grid(
            problem.build_x_fun(c), x_min=problem.a, x_max=problem.b, n_intervals=math.ceil(1.0 / x_resolution)
        )
        return FunctionCurveDescription.from_grid_values(
            a=problem.a, b=problem.b, c=c, x_resolution=x_resolution, grid_x=grid_x, grid_y=grid_y
        )
