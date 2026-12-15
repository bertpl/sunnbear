"""This category holds functions that apply the same step several times, each time at a finer scale.

Each formula starts from the line ``x - c`` and adds a wobble per step, smaller than the wobble of the step before. The
scale ``s`` of a step says how much smaller: its wobble is ``s`` times as small as that of the first step.

A step keeps the existing roots. It adds a root wherever the function before the step passes ``1/s`` or ``-1/s``.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_recursive_wobble_1, f02_recursive_wobble_2


class RecursivePatterns(FormulaCategory):
    """`RecursivePatterns` is the category of functions that apply the same step several times at finer scales."""

    number = (3, 3, 1)
    name = "Recursive patterns"
    description = (
        "Functions that apply the same step several times, each time at a finer scale, such as a line that gets a "
        "smaller wobble at every step. Each wobble adds roots, and the new roots lie ever closer together."
    )
