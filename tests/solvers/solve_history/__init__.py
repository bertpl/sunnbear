"""This package holds the helper that the solver tests share to read a solve's history."""


def intervals_and_steps(history: tuple[tuple[float, float], ...]) -> list[tuple[tuple[float, float], float]]:
    """Return, for each evaluation after the 2 interval bounds, the interval before it and its x-value.

    Args:
        history: The ``(x, f(x))`` pairs of a solve of an increasing function, starting with the 2 interval bounds.
    """
    a, b = history[0][0], history[1][0]
    steps = []
    for x, fx in history[2:]:
        steps.append(((a, b), x))
        if fx > 0.0:
            b = x
        else:
            a = x
    return steps
