"""This category holds functions that are constant on intervals between their sign changes.

On a flat interval, a solver's probes all return the same value, so the values tell it nothing about where the
function changes sign.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_tanh_topologist_s_sine


class FlatIntervals(FormulaCategory):
    """`FlatIntervals` is the category of functions that are constant on intervals between their sign changes."""

    number = (3, 2, 5)
    name = "Flat intervals"
    description = (
        "Functions that are constant on intervals between their sign changes, so that several probes in a row return "
        "the same value and tell a solver nothing about where the function changes sign."
    )
