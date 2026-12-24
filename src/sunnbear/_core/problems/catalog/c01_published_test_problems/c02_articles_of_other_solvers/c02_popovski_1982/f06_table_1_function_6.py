"""This module holds a formula of Popovski (1982)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Popovski1982Table1Function6(Formula):
    """This formula comes from Popovski (1982).

    The source's function is ``(((x*x - 6)*x - 8)*x - 3)*x^4 - 1``; the formula's intervals are ``[-5, 0]`` and
    ``[0, 5]``.
    """

    number = (1, 2, 2, 6)
    name = "Table 1, function 6"
    stable_id = "wte6xewy"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return (((x * x - 6.0) * x - 8.0) * x - 3.0) * x**4 - 1.0

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((-5.0, 0.0, 10.0), (0.0, 5.0, 10.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": -5.0, "b": 0.0, "c_scale": 10.0}, x=-3.5, c=0.0, expected=15239.72265625),
        FormulaTestCase.value(
            params={"a": -5.0, "b": 0.0, "c_scale": 10.0}, x=-3.5, c=0.125, expected=208050.0654449463
        ),
        FormulaTestCase.value(params={"a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=-119.65234375),
        FormulaTestCase.interval_bounds(params={"a": -5.0, "b": 0.0, "c_scale": 10.0}, expected=(-5.0, 0.0)),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 5.0, "c_scale": 10.0}, expected=(0.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Popovski1982Table1Function6Presentation(FormulaPresentation, formula=Popovski1982Table1Function6):
    """This class declares what a reader sees of `Popovski1982Table1Function6`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Table 1, function 6"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = (
        r"\left(\left(\left(\tmp{u} \tmp{u} - 6\right) \tmp{u} - 8\right) \tmp{u} - 3\right) "
        r"\tmp{u}^{4} - 1"
    )
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"$\tmp{u}^4 (\tmp{u} + 1)^3 (\tmp{u} - 3) - 1$ multiplied out, with 1 root on each published interval, "
        r"flat around $\x = 10 \c$ and steep beyond both roots."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
