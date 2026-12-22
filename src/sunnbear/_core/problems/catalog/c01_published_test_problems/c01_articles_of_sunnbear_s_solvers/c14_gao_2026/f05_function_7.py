"""This module holds a formula of Gao (2026).

The formula comes from the row with the key ``T4.7`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Gao2026Function7(Formula):
    """This formula comes from Gao (2026).

    The survey writes the source's function as ``0`` if ``x = 0``; ``x*exp(-1/x^2)`` if ``x != 0``; the formula's
    intervals are ``[-1, 4]``; ``[-2, 5]``; ``[-1, 10]``; ``[-5, 50]``; ``[-10, 100]``.
    """

    number = (1, 1, 14, 5)
    name = "Function 7"
    stable_id = "w17sz7q7"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        # below 1e-100, float64 rounds x*exp(-1/x^2) to 0, and x**2 underflows to 0
        if abs(x) < 1e-100:
            return 0.0
        else:
            return x * math.exp(-1 / x**2)

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=(
                    (-1.0, 4.0, 10.0),
                    (-2.0, 5.0, 10.0),
                    (-1.0, 10.0, 10.0),
                    (-5.0, 50.0, 100.0),
                    (-10.0, 100.0, 100.0),
                ),
                summary="The published intervals.",
            ),
        )

    # a case with `atol=0.0` has an expected value so small that the default `atol`
    # would accept any value near 0, 0 among them
    test_cases = (
        FormulaTestCase.value(
            params={"a": -1.0, "b": 4.0, "c_scale": 10.0}, x=0.5, c=0.0, expected=0.00915781944436709
        ),
        FormulaTestCase.value(
            params={"a": -1.0, "b": 4.0, "c_scale": 10.0}, x=0.5, c=0.125, expected=-0.12675998655454956
        ),
        FormulaTestCase.value(params={"a": -1.0, "b": 4.0, "c_scale": 10.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"a": -1.0, "b": 4.0, "c_scale": 10.0}, x=1e-200, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"a": -2.0, "b": 5.0, "c_scale": 10.0}, x=0.1, c=0.0, expected=3.7200759760208773e-45, atol=0.0
        ),
        FormulaTestCase.value(
            params={"a": -1.0, "b": 10.0, "c_scale": 10.0}, x=2.3, c=0.0, expected=1.9038405842623145
        ),
        FormulaTestCase.value(
            params={"a": -5.0, "b": 50.0, "c_scale": 100.0}, x=11.5, c=0.0, expected=11.413371409313232
        ),
        FormulaTestCase.value(
            params={"a": -10.0, "b": 100.0, "c_scale": 100.0}, x=23.0, c=0.0, expected=22.956562808012574
        ),
        FormulaTestCase.interval_bounds(params={"a": -1.0, "b": 4.0, "c_scale": 10.0}, expected=(-1.0, 4.0)),
        FormulaTestCase.interval_bounds(params={"a": -2.0, "b": 5.0, "c_scale": 10.0}, expected=(-2.0, 5.0)),
        FormulaTestCase.interval_bounds(params={"a": -1.0, "b": 10.0, "c_scale": 10.0}, expected=(-1.0, 10.0)),
        FormulaTestCase.interval_bounds(params={"a": -5.0, "b": 50.0, "c_scale": 100.0}, expected=(-5.0, 50.0)),
        FormulaTestCase.interval_bounds(params={"a": -10.0, "b": 100.0, "c_scale": 100.0}, expected=(-10.0, 100.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Gao2026Function7Presentation(FormulaPresentation, formula=Gao2026Function7):
    """This class declares what a reader sees of `Gao2026Function7`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Table 4, function 7"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } |\tmp{u}| < 10^{-100} \\ "
        r"\tmp{u} e^{-1/\tmp{u}^2} & \text{otherwise} "
        r"\end{cases}"
    )
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A function odd about its root, with all derivatives 0 there, so flat that it is exactly 0 in floating "
        "point on a band 0.073 wide."
    )
    notes = (
        r"The expression is 0 for $|\tmp{u}| < 10^{-100}$, where float64 rounds $\tmp{u} e^{-1/\tmp{u}^2}$ to 0 "
        r"anyway; the published function is 0 only at $\tmp{u} = 0$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
