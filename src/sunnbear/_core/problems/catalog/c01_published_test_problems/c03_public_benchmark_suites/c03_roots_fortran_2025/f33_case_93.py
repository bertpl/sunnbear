"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``93–94`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class RootsFortran2025Case93(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``(x - 10.0)*x + 23.0 - x^0.4``; the formula's intervals are ``[0, 6]
    (93), [6, 8] (94)``.

    a different root in each bracket
    """

    number = (1, 3, 3, 33)
    name = "Case 93"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return (x - 10.0) * x + 23.0 - x**0.4

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((0.0, 6.0, 10.0), (6.0, 8.0, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.0, "b": 6.0, "c_scale": 10.0}, x=1.8, c=0.0, expected=6.97494618097175),
        FormulaTestCase.value(params={"a": 0.0, "b": 6.0, "c_scale": 10.0}, x=1.8, c=0.15, expected=19.472199149432587),
        FormulaTestCase.value(params={"a": 6.0, "b": 8.0, "c_scale": 1.0}, x=6.6, c=0.0, expected=-1.5672453070053973),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 6.0, "c_scale": 10.0}, expected=(0.0, 6.0)),
        FormulaTestCase.interval_bounds(params={"a": 6.0, "b": 8.0, "c_scale": 1.0}, expected=(6.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case93Presentation(FormulaPresentation, formula=RootsFortran2025Case93):
    """This class declares what a reader sees of `RootsFortran2025Case93`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "root_tests.f90, case 93–94"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\left(\tmp{u} - 10\right) \tmp{u} + 23 - \tmp{u}^{0.4}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"A quadratic minus $\tmp{u}^{0.4}$, with 1 root on each published interval and an infinite slope where the"
        r" function's domain starts."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
