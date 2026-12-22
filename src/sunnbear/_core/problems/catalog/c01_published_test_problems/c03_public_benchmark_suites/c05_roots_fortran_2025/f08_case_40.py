"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``40`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class RootsFortran2025Case40(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``(x - 1.0)^5``; the formula's interval is ``[0, 10]``.
    """

    number = (1, 3, 5, 8)
    name = "Case 40"
    stable_id = "jpe2as6u"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return (x - 1.0) ** 5

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 10.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=3.0, c=0.0, expected=32.0),
        FormulaTestCase.value(params={}, x=3.0, c=0.25, expected=-0.03125),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case40Presentation(FormulaPresentation, formula=RootsFortran2025Case40):
    """This class declares what a reader sees of `RootsFortran2025Case40`."""

    param_presentations = ()
    location_in_publication = "root_tests.f90, case 40"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\left(\tmp{u} - 1\right)^{5}"
    interval = "[0, 10]"
    summary = "A 5th power that stays below $10^{-4}$ in magnitude within 0.15 of its root of multiplicity 5."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
