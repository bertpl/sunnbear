"""This module holds a formula of Atkinson (1989).

The formula comes from the row with the key ``(1.3.6)`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Atkinson1989Equation136(Formula):
    """This formula comes from Atkinson (1989).

    The survey writes the source's function as ``x^3 - 3*x^2 + 3*x - 1``; the formula's intervals are `[0, 2]` (Figure
    1.1); `[0.998, 1.002]` (Figure 1.2).

    Equals `(x - 1)^3`. Chapter 1 evaluates it in single precision: Figure 1.1 graphs it on `[0, 2]`, where it looks
    smooth; at 640 points of `[0.998, 1.002]` the values form a band around 0 (Figure 1.2).
    """

    number = (1, 4, 2, 2)
    name = "Equation (1.3.6)"
    stable_id = "q8h1tn00"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return x**3 - 3 * x**2 + 3 * x - 1

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((0.0, 2.0, 1.0), (0.998, 1.002, 0.01)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.0, "b": 2.0, "c_scale": 1.0}, x=0.6, c=0.0, expected=-0.06400000000000002),
        FormulaTestCase.value(params={"a": 0.0, "b": 2.0, "c_scale": 1.0}, x=0.6, c=0.5, expected=-0.7290000000000001),
        FormulaTestCase.value(
            params={"a": 0.998, "b": 1.002, "c_scale": 0.01}, x=1.0014, c=0.0, expected=2.744000000000399e-09
        ),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 2.0, "c_scale": 1.0}, expected=(0.0, 2.0)),
        FormulaTestCase.interval_bounds(params={"a": 0.998, "b": 1.002, "c_scale": 0.01}, expected=(0.998, 1.002)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Atkinson1989Equation136Presentation(FormulaPresentation, formula=Atkinson1989Equation136):
    """This class declares what a reader sees of `Atkinson1989Equation136`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Eq. (1.3.6)"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\tmp{u}^{3} - 3 \tmp{u}^{2} + 3 \tmp{u} - 1"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"$(\tmp{u} - 1)^3$ written out as a polynomial, whose sign within about $10^{-5}$ of the triple root comes"
        r" from rounding errors."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
