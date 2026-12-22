"""This module holds a formula of Anderson, Björck (1973).

The formula comes from the row with the key ``Ex. 6`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class AndersonBjorck1973Exercise6(Formula):
    """This formula comes from Anderson, Björck (1973).

    The survey writes the source's function as ``exp(-n*x)*(x - 1) + x^n``, with the parameters ``n = 1, 5, 10, 15,
    20``; the formula's interval is ``[0, 1]``.
    """

    number = (1, 1, 3, 1)
    name = "Exercise 6"
    stable_id = "n3948ovs"
    param_names = ("n",)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.exp(-n * x) * (x - 1) + x**n

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("n",),
                rows=((1.0,), (5.0,), (10.0,), (15.0,), (20.0,)),
                summary="The published parameter values.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0}, x=0.3, c=0.0, expected=-0.21857275447720254),
        FormulaTestCase.value(params={"n": 1.0}, x=0.3, c=0.25, expected=-0.8536679532756783),
        FormulaTestCase.value(params={"n": 5.0}, x=0.3, c=0.0, expected=-0.1537611121039009),
        FormulaTestCase.value(params={"n": 10.0}, x=0.3, c=0.0, expected=-0.03484504295750476),
        FormulaTestCase.value(params={"n": 15.0}, x=0.3, c=0.0, expected=-0.007776283227862616),
        FormulaTestCase.value(params={"n": 20.0}, x=0.3, c=0.0, expected=-0.0017351264887986073),
        FormulaTestCase.interval_bounds(params={"n": 1.0}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AndersonBjorck1973Exercise6Presentation(FormulaPresentation, formula=AndersonBjorck1973Exercise6):
    """This class declares what a reader sees of `AndersonBjorck1973Exercise6`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    location_in_publication = "Ex. 6"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{- \param{n} \tmp{u}} \left(\tmp{u} - 1\right) + \tmp{u}^{\param{n}}"
    interval = "[0, 1]"
    summary = (
        r"An increasing function with 1 root, flatter around it as $\param{n}$ grows, and below $10^{-3}$ in "
        r"magnitude on a band 0.38 wide around that root at $\param{n} = 20$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
