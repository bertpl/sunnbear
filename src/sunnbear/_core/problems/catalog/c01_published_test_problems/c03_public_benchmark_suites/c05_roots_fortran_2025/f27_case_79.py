"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``79–82`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class RootsFortran2025Case79(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``(((x - 20.0)*x + 133.0)*x - 330.0)*x + 236.0``; the formula's intervals
    are ``[0, 2] (79), [2, 4] (80), [4, 8] (81), [8, 9] (82)``.

    a different root in each bracket
    """

    number = (1, 3, 5, 27)
    name = "Case 79"
    stable_id = "p2ica1am"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return (((x - 20.0) * x + 133.0) * x - 330.0) * x + 236.0

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((0.0, 2.0, 1.0), (2.0, 4.0, 1.0), (4.0, 8.0, 10.0), (8.0, 9.0, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.0, "b": 2.0, "c_scale": 1.0}, x=0.6, c=0.0, expected=81.6896),
        FormulaTestCase.value(params={"a": 0.0, "b": 2.0, "c_scale": 1.0}, x=0.6, c=0.5, expected=204.3101),
        FormulaTestCase.value(params={"a": 2.0, "b": 4.0, "c_scale": 1.0}, x=2.6, c=0.0, expected=-28.742399999999996),
        FormulaTestCase.value(params={"a": 4.0, "b": 8.0, "c_scale": 10.0}, x=5.2, c=0.0, expected=35.3216),
        FormulaTestCase.value(params={"a": 8.0, "b": 9.0, "c_scale": 1.0}, x=8.3, c=0.0, expected=-30.53789999999998),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 2.0, "c_scale": 1.0}, expected=(0.0, 2.0)),
        FormulaTestCase.interval_bounds(params={"a": 2.0, "b": 4.0, "c_scale": 1.0}, expected=(2.0, 4.0)),
        FormulaTestCase.interval_bounds(params={"a": 4.0, "b": 8.0, "c_scale": 10.0}, expected=(4.0, 8.0)),
        FormulaTestCase.interval_bounds(params={"a": 8.0, "b": 9.0, "c_scale": 1.0}, expected=(8.0, 9.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case79Presentation(FormulaPresentation, formula=RootsFortran2025Case79):
    """This class declares what a reader sees of `RootsFortran2025Case79`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "root_tests.f90, case 79–82"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\left(\left(\left(\tmp{u} - 20\right) \tmp{u} + 133\right) \tmp{u} - 330\right) " r"\tmp{u} + 236"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A quartic symmetric about its local maximum, with 1 root on each published interval and a local minimum "
        "2.92 on each side of that maximum."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
