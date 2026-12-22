"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.1-12`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise2112(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``(x + 2)*(x + 1)^2*x*(x - 1)^3*(x - 2)``; the formula's intervals are
    `[-1.5, 2.5]`; `[-0.5, 2.4]`; `[-0.5, 3]`; `[-3, -0.5]`.

    As 2.1-11, with -1 a double zero.
    """

    number = (1, 4, 7, 23)
    name = "Exercise 2.1-12"
    stable_id = "hlxch8ug"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return (x + 2) * (x + 1) ** 2 * x * (x - 1) ** 3 * (x - 2)

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((-1.5, 2.5, 10.0), (-0.5, 2.4, 1.0), (-0.5, 3.0, 10.0), (-3.0, -0.5, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": -1.5, "b": 2.5, "c_scale": 10.0}, x=-0.3, c=0.0, expected=-1.26276969),
        FormulaTestCase.value(
            params={"a": -1.5, "b": 2.5, "c_scale": 10.0}, x=-0.3, c=0.1, expected=-3.288375090000001
        ),
        FormulaTestCase.value(params={"a": -0.5, "b": 2.4, "c_scale": 1.0}, x=0.37, c=0.0, expected=0.6708114349200621),
        FormulaTestCase.value(
            params={"a": -0.5, "b": 3.0, "c_scale": 10.0}, x=0.55, c=0.0, expected=0.4452170726953124
        ),
        FormulaTestCase.value(
            params={"a": -3.0, "b": -0.5, "c_scale": 1.0}, x=-2.25, c=0.0, expected=128.2276153564453
        ),
        FormulaTestCase.interval_bounds(params={"a": -1.5, "b": 2.5, "c_scale": 10.0}, expected=(-1.5, 2.5)),
        FormulaTestCase.interval_bounds(params={"a": -0.5, "b": 2.4, "c_scale": 1.0}, expected=(-0.5, 2.4)),
        FormulaTestCase.interval_bounds(params={"a": -0.5, "b": 3.0, "c_scale": 10.0}, expected=(-0.5, 3.0)),
        FormulaTestCase.interval_bounds(params={"a": -3.0, "b": -0.5, "c_scale": 1.0}, expected=(-3.0, -0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise2112Presentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise2112):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise2112`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Exercise 2.1-12"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = (
        r"\left(\tmp{u} + 2\right) \left(\tmp{u} + 1\right)^{2} \tmp{u} \left(\tmp{u} - 1\right)^{3}"
        r" \left(\tmp{u} - 2\right)"
    )
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A polynomial with 5 distinct roots, 1 of them a double root at which the sign does not change, and 1 to 4 "
        "of the 5 on each published interval."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
