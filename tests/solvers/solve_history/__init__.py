"""This package holds the helper that the solver tests share to read a solve's history."""

from sunnbear.solvers import Interval


def intervals_and_x_values(history: tuple[tuple[float, float], ...]) -> list[tuple[Interval, float]]:
    """Return, for each evaluation after the 2 interval bounds, the interval before it and its x-value.

    Args:
        history: The ``(x, f(x))`` pairs of a solve, starting with the lower and then the upper interval bound.
    """
    (a, fa), (b, fb), *evaluations = history
    interval = Interval.from_interval_bounds(a, b, fa, fb)
    steps = []
    for x, fx in evaluations:
        steps.append((interval, x))
        interval = interval.split_at(x, fx)
    return steps
