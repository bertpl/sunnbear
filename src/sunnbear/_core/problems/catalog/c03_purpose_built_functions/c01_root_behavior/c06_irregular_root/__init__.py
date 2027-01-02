"""This category holds functions with 1 irregular root: close to it, they resemble no single power of ``x - c``.

Each formula is a line times a positive factor that goes up and down toward the root, or a power of the distance to the
root whose exponent switches between 2 values toward the root:

- `LogPeriodicSwings` swings in the same way at every scale, over the whole interval;
- `FadingLogPeriodicSwings` has the same swings, but only close to the root;
- `AcceleratingSwings` swings ever faster toward the root;
- `AlternatingPower` is flat and steep in turn, with a jump at each change;
- `LineWithNotches` comes close to 0 in pairs of notches, which lie ever closer to the root.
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
    """`IrregularRoot` is the category of functions with 1 root, whose swings, notches or jumps continue close to it."""

    number = (3, 1, 6)
    name = "Irregular root"
    description = (
        "Functions with 1 root, close to which they look like neither a line nor any other simple curve. Most are a "
        "line times a factor that goes up and down toward the root, in swings or in narrow notches. Another is flat "
        "and steep in turn, with a jump at each change."
    )
