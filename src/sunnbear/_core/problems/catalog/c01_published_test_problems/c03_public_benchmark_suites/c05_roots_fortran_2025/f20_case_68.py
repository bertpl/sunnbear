"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``68`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class RootsFortran2025Case68(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``x - 3.0*log(x)``; the formula's interval is ``[1, 2.1]``.
    """

    number = (1, 3, 5, 20)
    name = "Case 68"
    stable_id = "p45luuz6"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x - 3.0 * math.log(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 2.1)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.33, c=0.0, expected=0.4744631732990127),
        FormulaTestCase.value(params={}, x=1.33, c=0.275, expected=0.8943776992159103),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 2.1)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case68Presentation(FormulaPresentation, formula=RootsFortran2025Case68):
    """This class declares what a reader sees of `RootsFortran2025Case68`."""

    param_presentations = ()
    location_in_publication = "root_tests.f90, case 68"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u} - 3 \ln{\left(\tmp{u} \right)}"
    interval = "[1, 2.1]"
    summary = "A convex function, decreasing on the interval, with 1 simple root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
