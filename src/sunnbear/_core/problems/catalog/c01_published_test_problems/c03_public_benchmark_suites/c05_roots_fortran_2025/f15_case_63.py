"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``63`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class RootsFortran2025Case63(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``x^3 + 4.0*x^2 - 10.0``; the formula's interval is ``[0, 1.5]``.
    """

    number = (1, 3, 5, 15)
    name = "Case 63"
    stable_id = "vg63t8kp"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**3 + 4.0 * x**2 - 10.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.45, c=0.0, expected=-9.098875),
        FormulaTestCase.value(params={}, x=0.45, c=0.375, expected=-9.977078125),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case63Presentation(FormulaPresentation, formula=RootsFortran2025Case63):
    """This class declares what a reader sees of `RootsFortran2025Case63`."""

    param_presentations = ()
    location_in_publication = "root_tests.f90, case 63"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{3} + 4 \tmp{u}^{2} - 10"
    interval = "[0, 1.5]"
    summary = r"A cubic with a local minimum at $\x = \c$ and 1 root 1.37 above that minimum."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
