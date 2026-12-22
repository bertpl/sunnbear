"""This module holds a formula of Burkardt (2016).

The formula comes from the row with the key ``p10`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Burkardt2016ProblemP10(Formula):
    """This formula comes from Burkardt (2016).

    The survey writes the source's function as ``20.0*x/(100.0*x*x + 1.0)``; the formula's intervals are `[-10.0, 11.0]`
    (rang); `[-0.14, 1.0]` (starts 2 and 1).

    The source's starting points, in order, are `1.0`, `-0.14` and `0.041`.
    """

    number = (1, 3, 2, 10)
    name = "Problem p10"
    stable_id = "e731e5z8"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return 20.0 * x / (100.0 * x * x + 1.0)

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((-10.0, 11.0, 10.0), (-0.14, 1.0, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"a": -10.0, "b": 11.0, "c_scale": 10.0}, x=-3.7, c=0.0, expected=-0.05401459854014598
        ),
        FormulaTestCase.value(
            params={"a": -10.0, "b": 11.0, "c_scale": 10.0}, x=-3.7, c=0.525, expected=-0.022343579341550946
        ),
        FormulaTestCase.value(
            params={"a": -0.14, "b": 1.0, "c_scale": 1.0}, x=0.202, c=0.0, expected=0.7952129753562711
        ),
        FormulaTestCase.interval_bounds(params={"a": -10.0, "b": 11.0, "c_scale": 10.0}, expected=(-10.0, 11.0)),
        FormulaTestCase.interval_bounds(params={"a": -0.14, "b": 1.0, "c_scale": 1.0}, expected=(-0.14, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Burkardt2016ProblemP10Presentation(FormulaPresentation, formula=Burkardt2016ProblemP10):
    """This class declares what a reader sees of `Burkardt2016ProblemP10`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Problem p10"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\frac{20 \tmp{u}}{100 \tmp{u} \tmp{u} + 1}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A rational function with 1 root between a local minimum and a local maximum, both 0.1 from the root, "
        'decaying toward 0 farther out, referred to in the source as "The Repeller".'
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
