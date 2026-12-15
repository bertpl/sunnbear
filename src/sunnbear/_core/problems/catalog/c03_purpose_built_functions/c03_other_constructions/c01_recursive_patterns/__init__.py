"""This category holds functions that apply the same step several times, each time at a finer scale.

Both formulas start from the line ``x - c`` and add a wobble per step. A step puts a wobble around each root, small
compared with the wobble of the step before, which splits that root into 3 where the step before left enough height.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_recursive_wobble_1, f02_recursive_wobble_2


class RecursivePatterns(FormulaCategory):
    """`RecursivePatterns` is the category of functions that apply the same step several times at finer scales."""

    number = (3, 3, 1)
    name = "Recursive patterns"
    description = (
        "Functions that apply the same step several times, each time at a finer scale: a line that gets a wobble at "
        "every step, which splits its roots into more and more roots that lie ever closer together."
    )
