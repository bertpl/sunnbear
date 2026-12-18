"""This module holds a formula of Burkardt (2016).

The formula comes from the row with the key ``p06`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX


class Burkardt2016ProblemP06(Formula):
    """This formula comes from Burkardt (2016).

    The survey writes the source's function as ``exp(x) - 2.0 - 1.0/(10.0*x)^2 + 2.0/(100.0*x)^3``; the formula's
    intervals are `[0.00001, 20.0]` (rang); `[0.0002, 2.0]` (starts 1 and 2).

    The source's starting points, in order, are `0.0002` and `2.0`. The title has `- 2 / ( 100 * X )^3` where the code
    and the docstring have `+`. The function does not change sign on `rang`, `[0.00001, 20.0]`, which holds 2 roots,
    about `0.0001999992` and `0.7032048404`; `p06_root` returns only the 2nd, `0.7032048403631358`.

    The formula evaluates the published function at ``x*exp(-c*ln(b/a))`` on its interval: ``c`` scales x, so that the
    root moves by the factor ``(b/a)**c`` and never reaches 0.

    c-range calibration rejects a shift along x by ``c_scale*c`` on the interval ``[2e-4, 2]``. The lower bound lies
    next to a second root and to the pole at 0, where f changes by orders of magnitude, so that the shift either:

    - changes the sign of ``f(a)`` at the smallest ``c`` that calibration tries;
    - or leaves a c-range narrower than calibration accepts.
    """

    number = (1, 3, 1, 6)
    name = "Problem p06"
    param_names = ("a", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float) -> float:
        """Evaluate the published function at ``x*exp(-c*ln(b/a))``."""
        x = x * math.exp(-c * math.log(b / a))
        return math.exp(x) - 2.0 - 1.0 / (10.0 * x) ** 2 + 2.0 / (100.0 * x) ** 3

    def interval_bounds(self, a: float, b: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b"),
                rows=((1e-05, 20.0), (0.0002, 2.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 1e-05, "b": 20.0}, x=6.00001, c=0.0, expected=401.4325500332488),
        FormulaTestCase.value(params={"a": 1e-05, "b": 20.0}, x=6.00001, c=0.25, expected=-1.21936145441571),
        FormulaTestCase.value(params={"a": 0.0002, "b": 2.0}, x=0.60014, c=0.0, expected=-0.2053816516894782),
        FormulaTestCase.value(params={"a": 0.0002, "b": 2.0}, x=0.60014, c=0.25, expected=-3.705377741881709),
        FormulaTestCase.interval_bounds(params={"a": 1e-05, "b": 20.0}, expected=(1e-05, 20.0)),
        FormulaTestCase.interval_bounds(params={"a": 0.0002, "b": 2.0}, expected=(0.0002, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Burkardt2016ProblemP06Presentation(FormulaPresentation, formula=Burkardt2016ProblemP06):
    """This class declares what a reader sees of `Burkardt2016ProblemP06`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    location_in_publication = "Problem p06"
    definitions = ((r"\tmp{u}", r"\x e^{-\c \ln(\param{b}/\param{a})}"),)
    expression = (
        r"e^{\tmp{u}} - 2 - \frac{1}{\left(10 \tmp{u}\right)^{2}} + \frac{2}{\left(100 "
        r"\tmp{u}\right)^{3}}"
    )
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"A function with a pole of order 3 at $\x = 0$ and 2 roots, the lower one close to the pole; the narrow "
        "interval holds only the upper root."
    )
    notes = (
        (
            r"$\c$ scales x, so that the root moves by the factor $(\param{b}/\param{a})^{\c}$ and never reaches 0. "
            r"A shift along x would move the lower bound of the intervals across the pole at 0, because the shift per "
            r"unit of $\c$, each interval's width rounded to a power of 10, is orders of magnitude larger than the "
            "lower bound's distance from 0."
        ),
    )
    effect_of_c = ScalesX()
