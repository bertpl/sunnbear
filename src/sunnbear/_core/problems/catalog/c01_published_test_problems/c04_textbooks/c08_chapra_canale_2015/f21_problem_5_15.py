"""This module holds a formula of Chapra, Canale (2015).

The formula comes from the row with the key ``Prob. 5.15`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ChapraCanale2015Problem515(Formula):
    """This formula comes from Chapra, Canale (2015).

    The survey writes the source's function as ``v = sqrt(2*g*H)*tanh(sqrt(2*g*H)/(2*L)*t)``, with the parameters `g =
    9.81` m/s^2, `L = 4` m, `t = 2.5` s, `v = 5` m/s; the formula's interval is ``[0, 2]``.

    Unknown `H`, the initial head (m) of the cylindrical tank of Fig. P5.15; `L` is the pipe's length and `t` the
    elapsed time. Graphically, and by bisection and false position to `es = 1%`.

    The formula keeps its interval, adds ``c`` to the function's value, and does not shift x.

    c-range calibration rejects a shift along x, because a shift by any ``c > 0`` evaluates ``sqrt(2*g*x)`` left of
    ``a = 0``, outside its domain.
    """

    number = (1, 4, 8, 21)
    name = "Problem 5.15"
    stable_id = "bup0hbgx"
    param_names = ("g", "L", "t", "v")

    @staticmethod
    def parametrized_fun(x: float, c: float, g: float, L: float, t: float, v: float) -> float:
        """Evaluate the published function at ``x``, and add ``c``."""
        return (v) - (math.sqrt(2 * g * x) * math.tanh(math.sqrt(2 * g * x) / (2 * L) * t)) + c

    def interval_bounds(self, g: float, L: float, t: float, v: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("g", "L", "t", "v"), rows=((9.81, 4.0, 2.5, 5.0),), summary="The published parameter values."
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"g": 9.81, "L": 4.0, "t": 2.5, "v": 5.0}, x=0.6, c=0.0, expected=2.2884942505464694
        ),
        FormulaTestCase.value(
            params={"g": 9.81, "L": 4.0, "t": 2.5, "v": 5.0}, x=0.6, c=0.25, expected=2.5384942505464694
        ),
        FormulaTestCase.value(params={"g": 9.81, "L": 4.0, "t": 2.5, "v": 5.0}, x=0.0, c=-0.25, expected=4.75),
        FormulaTestCase.interval_bounds(params={"g": 9.81, "L": 4.0, "t": 2.5, "v": 5.0}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChapraCanale2015Problem515Presentation(FormulaPresentation, formula=ChapraCanale2015Problem515):
    """This class declares what a reader sees of `ChapraCanale2015Problem515`."""

    param_presentations = (
        ParamPresentation("g", latex_symbol="g", meaning=r"The gravitational acceleration, in $\mathrm{m/s^2}$."),
        ParamPresentation("L", latex_symbol="L", meaning="The pipe's length, in m."),
        ParamPresentation("t", latex_symbol="t", meaning="The time since the tank started to drain, in s."),
        ParamPresentation("v", latex_symbol="v", meaning="The target outflow velocity, in m/s."),
    )
    location_in_publication = "Prob. 5.15"
    expression = (
        r"\param{v} - \sqrt{2 \param{g} \x} \tanh{\left(\frac{\sqrt{2 \param{g} \x}}{2 \param{L}} "
        r"\param{t} \right)} + \c"
    )
    interval = "[0, 2]"
    summary = (
        "A target velocity minus the outflow velocity of a tank drained through a long pipe, as a decreasing "
        "function of the tank's initial head with 1 simple root."
    )
    notes = (
        r"$\x$ is the source's variable $H$, the tank's initial head, in m.",
        (
            r"$\c$ shifts the function along the y-axis, not along x as for most "
            r"published test problems, because a shift along x by any $\c > 0$ evaluates $\sqrt{2 \param{g} \x}$ left "
            "of 0, outside its domain."
        ),
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
