"""This module holds a formula of Moler (2004).

The formula comes from the row with the key ``§4.7#3`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import bessel_j0


class Moler2004Section47Function3(Formula):
    """This formula comes from Moler (2004).

    The survey writes the source's function as ``J0(x) - y``, with the parameters ``y = 0.5``; the formula's interval is
    ``[0, 2]``.

    §4.7 states the equation `J0(xi) = 0.5` and passes `F = @(x,y) besselj(0,x)-y`, or `B = @(x,n,y) besselj(n,x)-y`
    with `n = 0`, to `fzerotx` with `y = 0.5`. Result `xi = 1.5211`; Figure 4.2, which plots `J0(x)` on `[0, 10*pi]`,
    marks the point `(xi, J0(xi))`.
    """

    number = (1, 4, 4, 8)
    name = "Section 4.7, function 3"
    stable_id = "f3x2e752"
    param_names = ("y",)

    @staticmethod
    def parametrized_fun(x: float, c: float, y: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return bessel_j0(x) - y

    def interval_bounds(self, y: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("y",), rows=((0.5,),), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"y": 0.5}, x=0.6, c=0.0, expected=0.41200486349721077),
        FormulaTestCase.value(params={"y": 0.5}, x=0.6, c=0.5, expected=0.49750156206604),
        FormulaTestCase.interval_bounds(params={"y": 0.5}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Moler2004Section47Function3Presentation(FormulaPresentation, formula=Moler2004Section47Function3):
    """This class declares what a reader sees of `Moler2004Section47Function3`."""

    param_presentations = (ParamPresentation("y", latex_symbol="y"),)
    location_in_publication = "§4.7, function 3"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"J_{0}\left(\tmp{u}\right) - \param{y}"
    interval = "[0, 2]"
    summary = r"A function with a maximum at $\x = \c$ and 1 simple root on the interval, 1.52 above that maximum."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
