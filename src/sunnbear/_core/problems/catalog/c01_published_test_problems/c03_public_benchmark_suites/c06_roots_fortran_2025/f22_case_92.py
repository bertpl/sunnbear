"""This module holds a formula of roots-fortran (2025)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class RootsFortran2025Case92(Formula):
    """This formula comes from roots-fortran (2025).

    The source's function is ``exp(x) + x - 5.0``; the formula's interval is ``[0, 2]``.

    The case is meant to repeat a function of Popovski (1982), and the case's comment says that the root printed in that
    article is wrong. The article prints ``exp(x)*x - 5``, not ``exp(x) + x - 5``, and the printed root is right for
    ``exp(x)*x - 5``.
    """

    number = (1, 3, 6, 22)
    name = "Case 92"
    stable_id = "b2e7lkfj"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.exp(x) + x - 5.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.6, c=0.0, expected=-2.5778811996094912),
        FormulaTestCase.value(params={}, x=0.6, c=0.25, expected=-3.230932451406743),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case92Presentation(FormulaPresentation, formula=RootsFortran2025Case92):
    """This class declares what a reader sees of `RootsFortran2025Case92`."""

    param_presentations = ()
    location_in_publication = "root_tests.f90, case 92"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{\tmp{u}} + \tmp{u} - 5"
    interval = "[0, 2]"
    summary = "An increasing, convex function with 1 simple root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
