"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``95–98`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class RootsFortran2025Case95(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``(0.04*x - 0.4)*x + 0.5 - sin(x)``; the formula's intervals are ``[0, 1]
    (95), [1, 5] (96), [5, 7] (97), [7, 10] (98)``.

    a different root in each bracket
    """

    number = (1, 3, 3, 34)
    name = "Case 95"
    stable_id = "n3x6bv4b"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return (0.04 * x - 0.4) * x + 0.5 - math.sin(x)

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((0.0, 1.0, 1.0), (1.0, 5.0, 10.0), (5.0, 7.0, 1.0), (7.0, 10.0, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.0, "b": 1.0, "c_scale": 1.0}, x=0.3, c=0.0, expected=0.08807979333866044),
        FormulaTestCase.value(params={"a": 0.0, "b": 1.0, "c_scale": 1.0}, x=0.3, c=0.25, expected=0.43012083072932167),
        FormulaTestCase.value(params={"a": 1.0, "b": 5.0, "c_scale": 10.0}, x=2.2, c=0.0, expected=-0.9948964038195901),
        FormulaTestCase.value(params={"a": 5.0, "b": 7.0, "c_scale": 1.0}, x=5.6, c=0.0, expected=0.14566663787232156),
        FormulaTestCase.value(params={"a": 7.0, "b": 10.0, "c_scale": 1.0}, x=7.9, c=0.0, expected=-1.1625413418397719),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 1.0, "c_scale": 1.0}, expected=(0.0, 1.0)),
        FormulaTestCase.interval_bounds(params={"a": 1.0, "b": 5.0, "c_scale": 10.0}, expected=(1.0, 5.0)),
        FormulaTestCase.interval_bounds(params={"a": 5.0, "b": 7.0, "c_scale": 1.0}, expected=(5.0, 7.0)),
        FormulaTestCase.interval_bounds(params={"a": 7.0, "b": 10.0, "c_scale": 1.0}, expected=(7.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case95Presentation(FormulaPresentation, formula=RootsFortran2025Case95):
    """This class declares what a reader sees of `RootsFortran2025Case95`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "root_tests.f90, case 95–98"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\left(0.04 \tmp{u} - 0.4\right) \tmp{u} + 0.5 - \sin{\left(\tmp{u} \right)}"
    interval = r"[\param{a}, \param{b}]"
    summary = "A shallow parabola minus a sine, with 4 real roots in all, 1 on each of 4 adjacent intervals."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
