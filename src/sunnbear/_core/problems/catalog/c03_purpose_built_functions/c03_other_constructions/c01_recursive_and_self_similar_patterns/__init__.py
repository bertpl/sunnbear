"""This category holds functions that repeat the same pattern at ever finer scales.

**The recursive wobbles** apply the same step several times. They start from the line ``x - c`` and add a wobble per
step, smaller than the wobble of the step before. `RecursiveWobble2` is a signed power of `RecursiveWobble1`.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_recursive_wobble_1, f02_recursive_wobble_2


class RecursiveAndSelfSimilarPatterns(FormulaCategory):
    """`RecursiveAndSelfSimilarPatterns` is the category of functions that repeat a pattern at ever finer scales."""

    number = (3, 3, 1)
    name = "Recursive and self-similar patterns"
    description = (
        "Functions that repeat the same pattern at ever finer scales. They start from a line, to which each step of a "
        "recursion adds more roots and a wobble smaller than the one before."
    )
