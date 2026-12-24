"""This module holds the check that the formulas of the 2 Fresnel integrals share."""

from collections.abc import Callable


def holds_1_crossing_of_fresnel_level(
    fresnel_integral: Callable[..., float],
    r: float,
    lower: float,
    upper: float,
    *,
    first_maximum: float,
    first_minimum: float,
    second_maximum: float,
) -> bool:
    """Return whether a Fresnel integral crosses the level of its value at ``r`` only at ``r`` on ``[lower, upper]``.

    A Fresnel integral ``F`` is odd. On ``x > 0`` it rises to its first maximum, falls to its first minimum, and then
    ripples between those 2 values: each later maximum is lower, and each later minimum higher.

    - **For ``r`` before the first maximum,** ``F`` lies below the level everywhere left of ``r``. Right of ``r``, it
      crosses the level again unless the first minimum lies above it; ``upper`` must then come before that crossing.
    - **For ``r`` after the first maximum,** ``F`` crosses the level on the rise too, and ``lower`` must come after that
      crossing. Right of ``r``, it crosses the level again unless the second maximum lies below it; ``upper`` must then
      come before the first minimum.

    Args:
        fresnel_integral: The Fresnel integral ``F``.
        r: The x-value whose value of ``F`` is the level, of at least 0.
        lower: The lower bound of the interval, below ``r``.
        upper: The upper bound of the interval, above ``r``.
        first_maximum: The location of the first maximum of ``F`` on ``x > 0``.
        first_minimum: The location of its first minimum.
        second_maximum: The location of its second maximum.
    """
    level = fresnel_integral(r)
    if r <= first_maximum:
        is_level_below_ripples = level < fresnel_integral(first_minimum)
        return is_level_below_ripples or (upper <= first_minimum and fresnel_integral(upper) > level)
    elif r < first_minimum:
        is_level_above_ripples = level > fresnel_integral(second_maximum)
        return fresnel_integral(lower) > level and (is_level_above_ripples or upper <= first_minimum)
    else:
        return False
