"""This module computes the signed distances of x from the pole of a zeta function at 1 and from its root.

``d`` is the signed distance from the pole to the root at ``c = 0``: positive for a root right of the pole, negative for
a root left of it. The formula's domain is the side of the pole on which the root lies, so the domain ends at the pole.

``c`` moves the root to ``x = 1 + d + c``. It shifts x, except where ``c`` has the sign of ``d``: there, a shift would
move the pole toward the interval, so ``c`` stretches x about the pole instead, and the pole stays in place.

This way of applying ``c`` is `ShiftsOrStretchesX`.

The module also holds the lowest valid distance of a root and of a bound from the pole.
"""

import numba

from sunnbear._core.utils.double_double import two_sum
from sunnbear._core.utils.math_functions import offset_from_root

# At this distance of the root from the pole, a bound between them still leaves a wide enough range of ``c``.
LOWEST_DISTANCE_OF_ROOT_FROM_POLE = 2.0**-20
# For a bound closer to the pole than this, the range of ``c`` is too narrow for a valid test problem.
LOWEST_DISTANCE_OF_BOUND_FROM_POLE = 2.0**-30


@numba.njit
def distance_from_pole_and_offset_from_root(x: float, c: float, d: float) -> tuple[float, float]:
    """Return ``u - 1`` and ``u - (1 + d)``, with ``u`` the x-value after ``c`` is applied.

    Both values keep full precision where they are small:

    - ``u - 1``, next to the pole, comes from ``x - 1``, which is exact there;
    - ``u - (1 + d)``, next to the root, comes from ``x`` and the exact sum ``1 + d + c``. It does not come from
      ``x - 1``, because ``x - 1`` rounds where ``x`` is below 1/2, so several floats around the root would give the
      same offset.

    Args:
        x: The x-value.
        c: The value of ``c``.
        d: The signed distance from the pole to the root at ``c = 0``; it is not 0.
    """
    # offset_from_root adds c to the rounded 1 + d exactly, and subtracting `root_at_c_0.lo` corrects for the rounding
    # error of 1 + d
    root_at_c_0 = two_sum(1.0, d)
    offset = offset_from_root(x, c, root_at_c_0.hi) - root_at_c_0.lo
    if c * d > 0.0:
        stretch_factor = d / (d + c)
        return (x - 1.0) * stretch_factor, offset * stretch_factor
    else:
        return (x - 1.0) - c, offset
