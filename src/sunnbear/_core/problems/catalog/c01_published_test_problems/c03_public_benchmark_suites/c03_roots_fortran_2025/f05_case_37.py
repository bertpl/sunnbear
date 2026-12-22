"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``37`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class RootsFortran2025Case37(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``x^3 - 5.0*x^2 + 12.0*x - 8.0``; the formula's interval is ``[-10,
    10]``.
    """

    number = (1, 3, 3, 5)
    name = "Case 37"
    stable_id = "aj8emp62"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**3 - 5.0 * x**2 + 12.0 * x - 8.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-10.0, 10.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-4.0, c=0.0, expected=-200.0),
        FormulaTestCase.value(params={}, x=-4.0, c=0.5, expected=-1250.0),
        FormulaTestCase.interval_bounds(params={}, expected=(-10.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case37Presentation(FormulaPresentation, formula=RootsFortran2025Case37):
    """This class declares what a reader sees of `RootsFortran2025Case37`."""

    param_presentations = ()
    location_in_publication = "root_tests.f90, case 37"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{3} - 5 \tmp{u}^{2} + 12 \tmp{u} - 8"
    interval = "[-10, 10]"
    summary = (
        r"An increasing cubic with 1 real root and complex roots $2 + 10 \c \pm 2i$ near that root, which make the "
        r"cubic flattest close to the real root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
