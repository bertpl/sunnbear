"""This category holds functions with 1 irregular root, close to which they resemble no single power of the distance.

Each formula scales a line by a positive factor that goes up and down toward the root, or changes the power of the
distance to the root from 1 distance to the next:

- `LogPeriodicSwings` swings in the same way at every scale, over the whole interval;
- `FadingLogPeriodicSwings` has the same swings, but only close to the root;
- `AcceleratingSwings` swings ever faster toward the root;
- `AlternatingPower` is flat and steep in turn, with a jump at each change;
- `LineWithNotches` comes close to 0 at a few distances from the root.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_log_periodic_swings,
    f02_fading_log_periodic_swings,
    f03_accelerating_swings,
    f04_alternating_power,
    f05_line_with_notches,
)


class IrregularRoot(FormulaCategory):
    """`IrregularRoot` is the category of functions that go up and down, or jump, ever closer to their 1 root."""

    number = (3, 1, 6)
    name = "Irregular root"
    description = (
        "Functions with 1 root, close to which they look like neither a line nor any other simple curve. Most are a "
        "line whose size goes up and down toward the root, in swings or in narrow notches. Another is flat and steep "
        "in turn, with a jump at each change."
    )
