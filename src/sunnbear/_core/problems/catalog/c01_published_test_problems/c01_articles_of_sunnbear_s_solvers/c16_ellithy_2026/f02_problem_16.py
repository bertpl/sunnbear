"""This module holds a formula of Ellithy (2026).

The formula comes from the rows with the keys ``16`` and ``37`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Ellithy2026Problem16(Formula):
    """This formula comes from Ellithy (2026).

    The source prints 2 functions that differ only in the values of some constants; with those constants replaced by
    parameters, the 2 functions become 1 function, ``sin(k*x) - m*x``:

    - 16, with ``k = 10, m = 0.5``: ``sin(10*x) - 0.5*x``; the formula's interval is ``[0.1, 0.4]``
    - 37, with ``k = 20, m = 0.3``: ``sin(20*x) - 0.3*x``; the formula's interval is ``[0.05, 0.25]``
    """

    number = (1, 1, 16, 2)
    name = "Problem 16"
    stable_id = "g8uh9fel"
    param_names = ("k", "m", "a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, m: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return math.sin(k * x) - m * x

    def interval_bounds(self, k: float, m: float, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("k", "m", "a", "b", "c_scale"),
                rows=((10.0, 0.5, 0.1, 0.4, 0.1), (20.0, 0.3, 0.05, 0.25, 0.1)),
                summary="The published parameter values and intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"k": 10.0, "m": 0.5, "a": 0.1, "b": 0.4, "c_scale": 0.1}, x=0.19, c=0.0, expected=0.8513000876874145
        ),
        FormulaTestCase.value(
            params={"k": 10.0, "m": 0.5, "a": 0.1, "b": 0.4, "c_scale": 0.1},
            x=0.19,
            c=0.75,
            expected=0.8552639402605211,
        ),
        FormulaTestCase.value(
            params={"k": 20.0, "m": 0.3, "a": 0.05, "b": 0.25, "c_scale": 0.1},
            x=0.11,
            c=0.0,
            expected=0.7754964038195902,
        ),
        FormulaTestCase.interval_bounds(
            params={"k": 10.0, "m": 0.5, "a": 0.1, "b": 0.4, "c_scale": 0.1}, expected=(0.1, 0.4)
        ),
        FormulaTestCase.interval_bounds(
            params={"k": 20.0, "m": 0.3, "a": 0.05, "b": 0.25, "c_scale": 0.1}, expected=(0.05, 0.25)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ellithy2026Problem16Presentation(FormulaPresentation, formula=Ellithy2026Problem16):
    """This class declares what a reader sees of `Ellithy2026Problem16`."""

    param_presentations = (
        ParamPresentation("k", latex_symbol="k"),
        ParamPresentation("m", latex_symbol="m"),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "dataset.json, problems 16 and 37"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\sin{\left(\param{k} \tmp{u} \right)} - \param{m} \tmp{u}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"A function that falls through 1 simple root with a slope of about $-\param{k}$, close to the steepest "
        r"slope that the function reaches anywhere."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
