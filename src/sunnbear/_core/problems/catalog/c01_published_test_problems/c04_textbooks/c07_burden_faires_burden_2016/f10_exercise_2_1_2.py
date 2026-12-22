"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.1-2`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise212(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``3*(x + 1)*(x - 1/2)*(x - 1)``; the formula's intervals are `[-2, 1.5]`;
    `[-1.25, 2.5]`.

    Roots -1, 1/2 and 1. Bisection to `p3` on each interval.
    """

    number = (1, 4, 7, 10)
    name = "Exercise 2.1-2"
    stable_id = "wgql9igs"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return 3 * (x + 1) * (x - 1 / 2) * (x - 1)

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((-2.0, 1.5, 10.0), (-1.25, 2.5, 10.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"a": -2.0, "b": 1.5, "c_scale": 10.0}, x=-0.95, c=0.0, expected=0.42412500000000036
        ),
        FormulaTestCase.value(
            params={"a": -2.0, "b": 1.5, "c_scale": 10.0}, x=-0.95, c=0.0875, expected=-16.256109374999998
        ),
        FormulaTestCase.value(params={"a": -1.25, "b": 2.5, "c_scale": 10.0}, x=-0.125, c=0.0, expected=1.845703125),
        FormulaTestCase.interval_bounds(params={"a": -2.0, "b": 1.5, "c_scale": 10.0}, expected=(-2.0, 1.5)),
        FormulaTestCase.interval_bounds(params={"a": -1.25, "b": 2.5, "c_scale": 10.0}, expected=(-1.25, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise212Presentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise212):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise212`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Exercise 2.1-2"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"3 \left(\tmp{u} + 1\right) \left(\tmp{u} - \frac{1}{2}\right) \left(\tmp{u} - 1\right)"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A cubic with all 3 of its roots on both intervals, the upper 2 roots on either side of a shallow minimum "
        "of only $-0.33$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
