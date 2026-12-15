"""This category holds functions that repeat the same pattern at ever finer scales.

**The recursive wobbles** apply the same step several times. They start from the line ``x - c`` and add a wobble per
step, smaller than the wobble of the step before. The scale ``s`` of a step says how much smaller: its wobble is ``s``
times as small as that of the first step. A step keeps the existing roots. It adds a root wherever the function before
the step passes ``1/s`` or ``-1/s``.

**The log-periodic swings** are self-similar without a recursion: zooming in on the root by a fixed factor shows the
same curve, at every scale.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_recursive_wobble_1, f02_recursive_wobble_2, f03_log_periodic_swings


class RecursiveAndSelfSimilarPatterns(FormulaCategory):
    """`RecursiveAndSelfSimilarPatterns` is the category of functions that repeat a pattern at ever finer scales."""

    number = (3, 3, 1)
    name = "Recursive and self-similar patterns"
    description = (
        "Functions that repeat the same pattern at ever finer scales: a line that gets a smaller wobble, and so more "
        "roots, at every step of a recursion, and a line whose size swings in the same way at every distance from its "
        "root."
    )
