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

    The formula keeps its interval, adds ``c`` to the function's value, and does not shift x.

    c-range calibration rejects a shift along x on the interval ``[0, 6]``, because a shift by any ``c > 0`` evaluates
    ``x^0.4`` left of ``a = 0``, where it is not real.
    """

    number = (1, 3, 3, 33)
    name = "Case 93"
    stable_id = "n8nmeupl"
    param_names = ("a", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float) -> float:
        """Evaluate the published function at ``x``, and add ``c``."""
        return (x - 10.0) * x + 23.0 - x**0.4 + c

    def interval_bounds(self, a: float, b: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b"),
                rows=((0.0, 6.0), (6.0, 8.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.0, "b": 6.0}, x=1.8, c=0.0, expected=6.97494618097175),
        FormulaTestCase.value(params={"a": 0.0, "b": 6.0}, x=1.8, c=0.25, expected=7.22494618097175),
        FormulaTestCase.value(params={"a": 0.0, "b": 6.0}, x=0.0, c=-0.25, expected=22.75),
        FormulaTestCase.value(params={"a": 6.0, "b": 8.0}, x=6.6, c=0.0, expected=-1.5672453070053973),
        FormulaTestCase.value(params={"a": 6.0, "b": 8.0}, x=6.6, c=0.5, expected=-1.0672453070053973),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 6.0}, expected=(0.0, 6.0)),
        FormulaTestCase.interval_bounds(params={"a": 6.0, "b": 8.0}, expected=(6.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case93Presentation(FormulaPresentation, formula=RootsFortran2025Case93):
    """This class declares what a reader sees of `RootsFortran2025Case93`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    location_in_publication = "root_tests.f90, case 93–94"
    expression = r"\left(\x - 10\right) \x + 23 - \x^{0.4} + \c"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"A quadratic minus $\x^{0.4}$, with 1 root on each published interval and an infinite slope at $\x = 0$, "
        "where the function's domain starts."
    )
    notes = (
        (
            r"$\c$ shifts the function along the y-axis, not along x as for most published test problems, because on "
            r"the interval $[0, 6]$ a shift along x by any $\c > 0$ evaluates $\x^{0.4}$ left of 0, where "
            "it is not real."
        ),
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
