"""This module holds a formula of Naghipoor, Ahmadian, Soheili (2008).

The formula comes from the row with the key ``T1.2`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class NaghipoorAhmadianSoheili2008Equation2(Formula):
    """This formula comes from Naghipoor, Ahmadian, Soheili (2008).

    The survey writes the source's function as ``11*x^11 - 1``; the formula's interval is ``[0.1, 0.9]``.

    Table 1 prints the final iterate `x_n` as `0.8041330975`.
    """

    number = (1, 2, 7, 2)
    name = "Equation 2"
    stable_id = "ne8uqakc"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 11 * x**11 - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.1, 0.9)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.34, c=0.0, expected=-0.9999227922719982),
        FormulaTestCase.value(params={}, x=0.34, c=0.2, expected=-0.9999999955454784),
        FormulaTestCase.interval_bounds(params={}, expected=(0.1, 0.9)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class NaghipoorAhmadianSoheili2008Equation2Presentation(
    FormulaPresentation, formula=NaghipoorAhmadianSoheili2008Equation2
):
    """This class declares what a reader sees of `NaghipoorAhmadianSoheili2008Equation2`."""

    param_presentations = ()
    location_in_publication = "Table 1, equation 2"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"11 \tmp{u}^{11} - 1"
    interval = "[0.1, 0.9]"
    summary = (
        "An 11th power minus 1, with 1 root, steep toward the upper bound and within 0.01 of $-1$ on the interval "
        "more than 0.28 below that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
