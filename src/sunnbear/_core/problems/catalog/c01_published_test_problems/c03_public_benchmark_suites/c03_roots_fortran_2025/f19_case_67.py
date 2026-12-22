"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``67`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class RootsFortran2025Case67(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``exp(x^2 + 7.0*x - 30.0) - 1.0``; the formula's interval is ``[1,
    3.1]``.
    """

    number = (1, 3, 3, 19)
    name = "Case 67"
    stable_id = "n68nijbz"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.exp(x**2 + 7.0 * x - 30.0) - 1.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 3.1)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.63, c=0.0, expected=-0.9999998796786793),
        FormulaTestCase.value(params={}, x=2.47, c=0.525, expected=-0.9999966346379238),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 3.1)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case67Presentation(FormulaPresentation, formula=RootsFortran2025Case67):
    """This class declares what a reader sees of `RootsFortran2025Case67`."""

    param_presentations = ()
    location_in_publication = "root_tests.f90, case 67"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{\tmp{u}^{2} + 7 \tmp{u} - 30} - 1"
    interval = "[1, 3.1]"
    summary = (
        "An exponential minus 1, steep at its 1 root on the interval and already within $10^{-3}$ of $-1$ at 0.56 "
        "below that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
