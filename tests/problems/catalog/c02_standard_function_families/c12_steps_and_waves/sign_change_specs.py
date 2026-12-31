"""This module holds the data for checking the sign of the triangle wave and the rectified sine wave next to their
roots, at ``c = 0``."""

import math

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_floats_from_root


# ==================================================================================================
#  Triangle wave
# ==================================================================================================
def roots_to_check_of_triangle_wave(problem, _c):
    """Return the roots on both sides of the first 2 and the last 2 maxima, at the distance ``(1 - d)/2``.

    The roots next to the other maxima are left out, because a wide interval holds millions of maxima. The function is
    positive toward the maximum.
    """
    d, b = problem.id.param_values
    x_last_maximum = 2 * math.floor(0.5 * b)
    return [
        RootToCheck(x=x_maximum + side * 0.5 * (1.0 - d), sign_right_of_root=-side)
        for x_maximum in sorted({0, min(2, x_last_maximum), max(0, x_last_maximum - 2), x_last_maximum})
        for side in (-1.0, 1.0)
    ]


def x_value_pairs_of_triangle_wave(problem, root):
    """Return the pair at ``10^-6`` from the root, because the floats near the largest ``b`` lie about ``10^-7``
    apart."""
    d, _ = problem.id.param_values
    # each root lies less than 1 from its maximum, and the maxima are the even integers
    x_maximum = 2.0 * round(0.5 * root.x)
    side = math.copysign(1.0, root.x - x_maximum)
    x_toward_maximum = x_maximum + side * (0.5 * (1.0 - d) - 1e-6)
    x_away_from_maximum = x_maximum + side * (0.5 * (1.0 - d) + 1e-6)
    return (tuple(sorted((x_toward_maximum, x_away_from_maximum))),)


# ==================================================================================================
#  Specs
# ==================================================================================================
SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(2, 12, 5),
        c_values=(0.0,),
        roots_to_check=roots_to_check_of_triangle_wave,
        x_value_pairs_around_root=x_value_pairs_of_triangle_wave,
    ),
    # This spec covers the rectified sine wave, at its root on the rise of the hump right of 0.
    SignChangeSpec(
        formula_number=(2, 12, 6),
        c_values=(0.0,),
        roots_to_check=lambda problem, _c: (
            RootToCheck(x=math.asin(problem.id.param_values[2]), sign_right_of_root=1.0),
        ),
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(4),
    ),
)
