"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``118`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class RootsFortran2025Case118(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``x^3 - x - 2.0``; the formula's interval is ``[1, 2]``.
    """

    number = (1, 3, 5, 36)
    name = "Case 118"
    stable_id = "kagp30kp"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**3 - x - 2.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.3, c=0.0, expected=-1.1029999999999998),
        FormulaTestCase.value(params={}, x=1.3, c=0.25, expected=-1.892375),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case118Presentation(FormulaPresentation, formula=RootsFortran2025Case118):
    """This class declares what a reader sees of `RootsFortran2025Case118`."""

    param_presentations = ()
    location_in_publication = "root_tests.f90, case 118"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{3} - \tmp{u} - 2"
    interval = "[1, 2]"
    summary = (
        "A cubic with 1 simple root, convex on the interval, and increasing from its local minimum 0.94 below that "
        "root."
    )
    notes = (
        (
            'The source takes this function from the example of the English Wikipedia article "ITP method", '
            "https://en.wikipedia.org/wiki/ITP_method."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
