"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``86–88`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class RootsFortran2025Case86(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``((x - 13.0)*x + 47.0)*x - 36.0 - sqrt(x)``; the formula's intervals are
    ``[0, 2] (86), [2, 6] (87), [6, 8] (88)``.

    a different root in each bracket

    The formula keeps its interval, adds ``c`` to the function's value, and does not shift x.

    c-range calibration rejects a shift along x on the interval ``[0, 2]``, because a shift by any ``c > 0`` evaluates
    ``sqrt(x)`` left of ``a = 0``, outside its domain.
    """

    number = (1, 3, 5, 30)
    name = "Case 86"
    stable_id = "pd8igfxw"
    param_names = ("a", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float) -> float:
        """Evaluate the published function at ``x``, and add ``c``."""
        return ((x - 13.0) * x + 47.0) * x - 36.0 - math.sqrt(x) + c

    def interval_bounds(self, a: float, b: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b"),
                rows=((0.0, 2.0), (2.0, 6.0), (6.0, 8.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.0, "b": 2.0}, x=0.6, c=0.0, expected=-13.038596669241484),
        FormulaTestCase.value(params={"a": 0.0, "b": 2.0}, x=0.6, c=0.25, expected=-12.788596669241484),
        FormulaTestCase.value(params={"a": 0.0, "b": 2.0}, x=0.0, c=-0.25, expected=-36.25),
        FormulaTestCase.value(params={"a": 2.0, "b": 6.0}, x=3.2, c=0.0, expected=12.259145618000167),
        FormulaTestCase.value(params={"a": 2.0, "b": 6.0}, x=3.2, c=0.5, expected=12.759145618000167),
        FormulaTestCase.value(params={"a": 6.0, "b": 8.0}, x=6.6, c=0.0, expected=-7.153046515733028),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 2.0}, expected=(0.0, 2.0)),
        FormulaTestCase.interval_bounds(params={"a": 2.0, "b": 6.0}, expected=(2.0, 6.0)),
        FormulaTestCase.interval_bounds(params={"a": 6.0, "b": 8.0}, expected=(6.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case86Presentation(FormulaPresentation, formula=RootsFortran2025Case86):
    """This class declares what a reader sees of `RootsFortran2025Case86`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    location_in_publication = "root_tests.f90, case 86–88"
    expression = r"\left(\left(\x - 13\right) \x + 47\right) \x - 36 - \sqrt{\x} + \c"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"A cubic minus $\sqrt{\x}$, with 1 root on each published interval and an infinite slope at $\x = 0$, "
        "where the function's domain starts."
    )
    notes = (
        (
            r"$\c$ shifts the function along the y-axis, not along x as for most published test problems, because on "
            r"the interval $[0, 2]$ a shift along x by any $\c > 0$ evaluates $\sqrt{\x}$ left of 0, "
            "outside its domain."
        ),
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
