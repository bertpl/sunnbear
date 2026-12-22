"""This module holds a formula of Tomov, Ganchovski (2026).

The formula comes from the row with the key ``(25)`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class TomovGanchovski2026Equation25(Formula):
    """This formula comes from Tomov, Ganchovski (2026).

    The survey writes the source's function as ``x`` if ``x <= 0``; ``x + x^2`` if ``x > 0``; the formula's intervals
    are ``[-1, 1]``; ``[-3, 1]``.

    Proposition 3.5 starts an AB phase on ``[-1, 1]``. The text after it starts the hybrid method on ``[-3, 1]``, whose
    first bisection leads to the same phase.
    """

    number = (1, 1, 15, 1)
    name = "Equation (25)"
    stable_id = "bed4qxfg"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        if x <= 0.0:
            return x
        else:
            return x + x**2

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((-1.0, 1.0, 1.0), (-3.0, 1.0, 10.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": -1.0, "b": 1.0, "c_scale": 1.0}, x=-0.4, c=0.0, expected=-0.4),
        FormulaTestCase.value(params={"a": -1.0, "b": 1.0, "c_scale": 1.0}, x=-0.4, c=0.5, expected=-0.9),
        FormulaTestCase.value(params={"a": -3.0, "b": 1.0, "c_scale": 10.0}, x=-1.8, c=0.0, expected=-1.8),
        FormulaTestCase.interval_bounds(params={"a": -1.0, "b": 1.0, "c_scale": 1.0}, expected=(-1.0, 1.0)),
        FormulaTestCase.interval_bounds(params={"a": -3.0, "b": 1.0, "c_scale": 10.0}, expected=(-3.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class TomovGanchovski2026Equation25Presentation(FormulaPresentation, formula=TomovGanchovski2026Equation25):
    """This class declares what a reader sees of `TomovGanchovski2026Equation25`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Section 3, Eq. (25)"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = (
        r"\begin{cases} "
        r"\tmp{u} & \text{if } \tmp{u} \le 0 \\ "
        r"\tmp{u} + \tmp{u}^2 & \text{otherwise} "
        r"\end{cases}"
    )
    interval = r"[\param{a}, \param{b}]"
    summary = "A piecewise function whose slope is continuous at its root and whose second derivative jumps there."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
