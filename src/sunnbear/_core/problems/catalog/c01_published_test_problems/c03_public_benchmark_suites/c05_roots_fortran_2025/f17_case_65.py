"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``65`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class RootsFortran2025Case65(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``(x - 1.0)^6 - 1.0``; the formula's interval is ``[1, 2.1]``.
    """

    number = (1, 3, 5, 17)
    name = "Case 65"
    stable_id = "n116z4o3"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (x - 1.0) ** 6 - 1.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 2.1)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.33, c=0.0, expected=-0.998708532031),
        FormulaTestCase.value(params={}, x=1.33, c=0.275, expected=-0.9999999723193593),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 2.1)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case65Presentation(FormulaPresentation, formula=RootsFortran2025Case65):
    """This class declares what a reader sees of `RootsFortran2025Case65`."""

    param_presentations = ()
    location_in_publication = "root_tests.f90, case 65"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(\tmp{u} - 1\right)^{6} - 1"
    interval = "[1, 2.1]"
    summary = "A 6th power minus 1 that stays within 0.01 of $-1$ from 0.54 to 1.46 below its 1 root on the interval."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
