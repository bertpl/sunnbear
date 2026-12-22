"""This module holds a formula of Borchers (2026).

The formula comes from the row with the key ``f2`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Borchers2026FunctionF2(Formula):
    """This formula comes from Borchers (2026).

    The survey writes the source's function as ``11*x^11 - 1``; the formula's interval is ``[0.4, 1.6]``.

    Printed root: `0.8041330975`
    """

    number = (1, 3, 5, 2)
    name = "Function f2"
    stable_id = "tz40g9xq"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 11 * x**11 - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.4, 1.6)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.76, c=0.0, expected=-0.4625448852563808),
        FormulaTestCase.value(params={}, x=0.76, c=0.3, expected=-0.9978535101773714),
        FormulaTestCase.interval_bounds(params={}, expected=(0.4, 1.6)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Borchers2026FunctionF2Presentation(FormulaPresentation, formula=Borchers2026FunctionF2):
    """This class declares what a reader sees of `Borchers2026FunctionF2`."""

    param_presentations = ()
    location_in_publication = "§5.6, f2"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"11 \tmp{u}^{11} - 1"
    interval = "[0.4, 1.6]"
    summary = (
        "An 11th power minus 1, with 1 root, steep toward the upper bound and within 0.01 of $-1$ on the interval "
        "more than 0.28 below that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
