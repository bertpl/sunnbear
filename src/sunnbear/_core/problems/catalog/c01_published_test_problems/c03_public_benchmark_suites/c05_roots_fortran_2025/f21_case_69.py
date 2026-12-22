"""This module holds a formula of roots-fortran (2025).

The formula comes from the rows with the keys ``69`` and ``105`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class RootsFortran2025Case69(Formula):
    """This formula comes from roots-fortran (2025).

    The source prints 2 functions that differ only in the values of some constants; with those constants replaced by
    parameters, the 2 functions become 1 function, ``x^2 - k``:

    - 69, with ``k = 1.0``: ``x^2 - 1.0``; the formula's interval is ``[0.1001, 10.0001]``
    - 105, with ``k = 10.0``: ``x^2 - 10.0``; the formula's interval is ``[3, 7]``

    105: Badr `P3`
    """

    number = (1, 3, 5, 21)
    name = "Case 69"
    stable_id = "fm0sh6r7"
    param_names = ("k", "a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return x**2 - k

    def interval_bounds(self, k: float, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("k", "a", "b", "c_scale"),
                rows=((1.0, 0.1001, 10.0001, 10.0), (10.0, 3.0, 7.0, 10.0)),
                summary="The published parameter values and intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"k": 1.0, "a": 0.1001, "b": 10.0001, "c_scale": 10.0}, x=3.0701, c=0.0, expected=8.42551401
        ),
        FormulaTestCase.value(
            params={"k": 1.0, "a": 0.1001, "b": 10.0001, "c_scale": 10.0}, x=3.0701, c=0.2475, expected=-0.64585599
        ),
        FormulaTestCase.value(
            params={"k": 10.0, "a": 3.0, "b": 7.0, "c_scale": 10.0}, x=4.2, c=0.0, expected=7.6400000000000015
        ),
        FormulaTestCase.interval_bounds(
            params={"k": 1.0, "a": 0.1001, "b": 10.0001, "c_scale": 10.0}, expected=(0.1001, 10.0001)
        ),
        FormulaTestCase.interval_bounds(params={"k": 10.0, "a": 3.0, "b": 7.0, "c_scale": 10.0}, expected=(3.0, 7.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case69Presentation(FormulaPresentation, formula=RootsFortran2025Case69):
    """This class declares what a reader sees of `RootsFortran2025Case69`."""

    param_presentations = (
        ParamPresentation("k", latex_symbol="k"),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "root_tests.f90, cases 69 and 105"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\tmp{u}^{2} - \param{k}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A parabola on 2 intervals, a wide one and a narrow one, each holding only the upper of the parabola's 2 roots."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
