"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.3-13`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise2313(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``230*x^4 + 18*x^3 + 9*x^2 - 221*x - 9``; the formula's intervals are
    `[-1, 0]`; `[0, 1]`.

    2 real zeros, 1 in each interval, to `1E-6`: false position and secant from the interval's endpoints, Newton from
    its midpoint.
    """

    number = (1, 4, 7, 39)
    name = "Exercise 2.3-13"
    stable_id = "ztulraj2"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return 230 * x**4 + 18 * x**3 + 9 * x**2 - 221 * x - 9

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((-1.0, 0.0, 1.0), (0.0, 1.0, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": -1.0, "b": 0.0, "c_scale": 1.0}, x=-0.7, c=0.0, expected=199.15899999999996),
        FormulaTestCase.value(params={"a": -1.0, "b": 0.0, "c_scale": 1.0}, x=-0.7, c=0.25, expected=380.9761875),
        FormulaTestCase.value(params={"a": 0.0, "b": 1.0, "c_scale": 1.0}, x=0.3, c=0.0, expected=-72.14099999999999),
        FormulaTestCase.interval_bounds(params={"a": -1.0, "b": 0.0, "c_scale": 1.0}, expected=(-1.0, 0.0)),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 1.0, "c_scale": 1.0}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise2313Presentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise2313):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise2313`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Exercise 2.3-13"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"230 \tmp{u}^{4} + 18 \tmp{u}^{3} + 9 \tmp{u}^{2} - 221 \tmp{u} - 9"
    interval = r"[\param{a}, \param{b}]"
    summary = "A quartic with 2 real roots, 1 on each published interval, and slopes of $-222$ and 666 at those roots."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
