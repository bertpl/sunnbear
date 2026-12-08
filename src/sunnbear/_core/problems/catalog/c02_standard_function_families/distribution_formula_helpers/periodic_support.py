"""This module holds what the formulas of a periodic distribution share: the conditions on the root and the interval.

The root lies on the density's falling flank, right of its mode at 0, and the interval spans less than 1 period.
"""

import math

# Every periodic formula adds these parameter conditions, which `is_periodic_root_and_interval_valid` checks, to those
# in `DENSITY_PARAM_CONDITIONS`.
PERIODIC_PARAM_CONDITIONS = (
    r"$0 < \param{r} < \pi$, the root on the falling flank",
    r"the interval spans less than 1 period, $(\param{d1} + \param{d2}) \param{r} < 2 \pi$",
)


def is_periodic_root_and_interval_valid(r: float, d1: float, d2: float) -> bool:
    """Return whether the root lies on the falling flank, ``0 < r < pi``, and the interval spans less than 1 period."""
    return 0.0 < r < math.pi and (d1 + d2) * r < math.tau
