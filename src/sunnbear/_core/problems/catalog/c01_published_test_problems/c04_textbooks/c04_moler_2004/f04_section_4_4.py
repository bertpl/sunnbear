"""This module holds a formula of Moler (2004).

The formula comes from the row with the key ``§4.3, §4.4; Ex. 4.1, 4.8`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import sign


class Moler2004Section44(Formula):
    """This formula comes from Moler (2004).

    The survey writes the source's function as ``sign(x - a)*sqrt(abs(x - a))``, with the parameters `a` free; `a = 2`
    in Figure 4.1 and Ex. 4.1; the formula's intervals are `[0, 4]` (Figure 4.1); `[1, 4]` (Ex. 4.1).

    §4.3 derives it as the function on which Newton's method cycles forever around its zero `x = a`; the convergence
    theory for Newton's method fails on it because `f'(x)` is unbounded as `x` tends to `a`. Figure 4.1 plots it with
    `ezplot` on `[0, 4]`. §4.4 and Ex. 4.8 ask how the secant method behaves on it.
    """

    number = (1, 4, 4, 4)
    name = "Section 4.4"
    stable_id = "rvkskb5b"
    param_names = ("x_star", "a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, x_star: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return sign(x - x_star) * math.sqrt(abs(x - x_star))

    def interval_bounds(self, x_star: float, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("x_star", "a", "b", "c_scale"),
                rows=((2.0, 0.0, 4.0, 10.0), (2.0, 1.0, 4.0, 1.0)),
                summary="The published parameter values and intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"x_star": 2.0, "a": 0.0, "b": 4.0, "c_scale": 10.0}, x=1.2, c=0.0, expected=-0.8944271909999159
        ),
        FormulaTestCase.value(
            params={"x_star": 2.0, "a": 0.0, "b": 4.0, "c_scale": 10.0}, x=1.2, c=0.1, expected=-1.3416407864998738
        ),
        FormulaTestCase.value(
            params={"x_star": 2.0, "a": 1.0, "b": 4.0, "c_scale": 1.0}, x=1.9, c=0.0, expected=-0.31622776601683805
        ),
        FormulaTestCase.interval_bounds(
            params={"x_star": 2.0, "a": 0.0, "b": 4.0, "c_scale": 10.0}, expected=(0.0, 4.0)
        ),
        FormulaTestCase.interval_bounds(
            params={"x_star": 2.0, "a": 1.0, "b": 4.0, "c_scale": 1.0}, expected=(1.0, 4.0)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Moler2004Section44Presentation(FormulaPresentation, formula=Moler2004Section44):
    """This class declares what a reader sees of `Moler2004Section44`."""

    param_presentations = (
        ParamPresentation("x_star", latex_symbol="x^*", meaning=r"The value of $\tmp{u}$ at the root."),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "§4.3, §4.4; Exercises 4.1, 4.8"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = (
        r"\operatorname{sgn}{\left(\tmp{u} - \param{x_star} \right)} \sqrt{\left|{\tmp{u} - "
        r"\param{x_star}}\right|}"
    )
    interval = r"[\param{a}, \param{b}]"
    summary = "The signed square root, with an infinite slope at its root."
    notes = (r"$\param{x_star}$ is the source's parameter $a$.",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
