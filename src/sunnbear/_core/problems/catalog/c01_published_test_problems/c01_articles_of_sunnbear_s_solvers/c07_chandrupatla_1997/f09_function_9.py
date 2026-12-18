"""This module holds a formula of Chandrupatla (1997).

The formula comes from the row with the key ``9`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX


class Chandrupatla1997Function9(Formula):
    """This formula comes from Chandrupatla (1997).

    The survey writes the source's function as ``exp(x) - 2 - 0.01/x^2 + 0.000002/x^3``; the formula's intervals are
    `[2E-4, 1]`; `[2E-4, 3]`; `[2E-4, 9]`; `[2E-4, 27]`; `[2E-4, 81]`.

    Printed zero: `x = 0.7032`.

    The formula evaluates the published function at ``x*exp(-c*ln(b/a))`` on its interval: ``c`` scales x, so that the
    root moves by the factor ``(b/a)**c`` and never reaches 0. As ``c`` goes from 0 to 1, the root moves by the
    interval's full width in log scale.

    c-range calibration rejects a shift along x by ``c_scale*c`` on every published interval. The lower bound lies next
    to a second root and to the pole at 0, where f changes by orders of magnitude, so that the shift either:

    - changes the sign of ``f(a)`` at the smallest ``c`` that calibration tries;
    - or leaves a c-range narrower than calibration accepts.
    """

    number = (1, 1, 7, 9)
    name = "Function 9"
    param_names = ("a", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float) -> float:
        """Evaluate the published function at ``x*exp(-c*ln(b/a))``."""
        x = x * math.exp(-c * math.log(b / a))
        return math.exp(x) - 2 - 0.01 / x**2 + 0.000002 / x**3

    def interval_bounds(self, a: float, b: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b"),
                rows=(
                    (0.0002, 1.0),
                    (0.0002, 3.0),
                    (0.0002, 9.0),
                    (0.0002, 27.0),
                    (0.0002, 81.0),
                ),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.0002, "b": 1.0}, x=0.30014, c=0.0, expected=-0.7608857084494749),
        FormulaTestCase.value(params={"a": 0.0002, "b": 1.0}, x=0.30014, c=0.25, expected=-8.769093581631264),
        FormulaTestCase.value(params={"a": 0.0002, "b": 3.0}, x=0.90014, c=0.0, expected=0.44760838287162796),
        FormulaTestCase.value(params={"a": 0.0002, "b": 3.0}, x=0.90014, c=0.25, expected=-2.423107406064466),
        FormulaTestCase.value(params={"a": 0.0002, "b": 9.0}, x=2.70014, c=0.0, expected=12.880443534868409),
        FormulaTestCase.value(params={"a": 0.0002, "b": 9.0}, x=0.123868, c=0.25, expected=-135.99740114601173),
        FormulaTestCase.value(params={"a": 0.0002, "b": 27.0}, x=8.10014, c=0.0, expected=3292.9291806949154),
        FormulaTestCase.value(params={"a": 0.0002, "b": 27.0}, x=0.239458, c=0.25, expected=-64.03944642544192),
        FormulaTestCase.value(params={"a": 0.0002, "b": 81.0}, x=24.3001, c=0.0, expected=35760150646.19565),
        FormulaTestCase.value(params={"a": 0.0002, "b": 81.0}, x=0.462917, c=0.25, expected=-30.355396483422293),
        FormulaTestCase.interval_bounds(params={"a": 0.0002, "b": 1.0}, expected=(0.0002, 1.0)),
        FormulaTestCase.interval_bounds(params={"a": 0.0002, "b": 3.0}, expected=(0.0002, 3.0)),
        FormulaTestCase.interval_bounds(params={"a": 0.0002, "b": 9.0}, expected=(0.0002, 9.0)),
        FormulaTestCase.interval_bounds(params={"a": 0.0002, "b": 27.0}, expected=(0.0002, 27.0)),
        FormulaTestCase.interval_bounds(params={"a": 0.0002, "b": 81.0}, expected=(0.0002, 81.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Chandrupatla1997Function9Presentation(FormulaPresentation, formula=Chandrupatla1997Function9):
    """This class declares what a reader sees of `Chandrupatla1997Function9`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    location_in_publication = "Table 1, function 9"
    definitions = ((r"\tmp{u}", r"\x e^{-\c \ln(\param{b}/\param{a})}"),)
    expression = r"e^{\tmp{u}} - 2 - \frac{0.01}{\tmp{u}^{2}} + \frac{2 \cdot 10^{-6}}{\tmp{u}^{3}}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"A function with a simple root and, below that root, a narrow dip to about $-3.7 \cdot 10^{4}$, a second "
        r"root, and a pole of order 3 at $\x = 0$."
    )
    notes = (
        (
            r"$\c$ scales x, so that the root moves by the factor $(\param{b}/\param{a})^{\c}$ and never reaches 0. "
            r"A shift along x would move the lower bound across the pole at 0, because the shift per unit of $\c$, the "
            "interval's width rounded to a power of 10, is orders of magnitude larger than the lower bound's distance "
            "from 0."
        ),
    )
    effect_of_c = ScalesX()
