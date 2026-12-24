"""This module checks whether a Fresnel integral crosses the level of its value at the root only once on an interval."""

from collections.abc import Callable


def is_fresnel_integral_level_crossed_only_at_r(
    fresnel_integral: Callable[..., float],
    r: float,
    lower: float,
    upper: float,
    *,
    x_of_first_maximum: float,
    x_of_first_minimum: float,
    x_of_second_maximum: float,
) -> bool:
    """Return whether a Fresnel integral crosses its value at ``r`` nowhere else on ``[lower, upper]``.

    A Fresnel integral ``F`` is odd. On ``x > 0`` it rises to its first maximum, falls to its first minimum, and then
    ripples between those 2 values: each later maximum is lower, and each later minimum higher. The level is ``F(r)``.

    For ``r`` at or after the first minimum, the function returns False, even where ``F`` crosses the level only at
    ``r``.

    Args:
        fresnel_integral: The Fresnel integral ``F``.
        r: The location of the root at ``c = 0``, at least 0.
        lower: The lower bound of the interval, below ``r``.
        upper: The upper bound of the interval, above ``r``.
        x_of_first_maximum: The location of the first maximum of ``F`` on ``x > 0``.
        x_of_first_minimum: The location of its first minimum.
        x_of_second_maximum: The location of its second maximum.
    """
    level = fresnel_integral(r)
    if r <= x_of_first_maximum:
        # F lies below the level everywhere left of r, so only a crossing right of r can add a root.
        if level < fresnel_integral(x_of_first_minimum):
            return True
        elif upper <= x_of_first_minimum:
            # F crosses the level again before its first minimum, and upper must come before that crossing.
            return fresnel_integral(upper) > level
        else:
            return False
    elif r < x_of_first_minimum:
        # F also crosses the level on the rise, and lower must come after that crossing.
        if fresnel_integral(lower) <= level:
            return False
        elif upper <= x_of_first_minimum:
            return True
        else:
            # F crosses the level again after its first minimum, unless its second maximum lies below the level.
            return level > fresnel_integral(x_of_second_maximum)
    else:
        return False
