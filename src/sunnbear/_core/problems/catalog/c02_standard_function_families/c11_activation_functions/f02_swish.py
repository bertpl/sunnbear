"""This formula is swish minus its value at the root, ``swish(x - c - x0) - swish(-x0)``."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import logistic

from .helpers import (
    EASIER_FURTHER_OUT_REMARK,
    HARDER_WHEN_WIDER_REMARK,
    HARDER_WHEN_WIDER_TO_THE_LEFT_REMARK,
    activation_recipes,
)


class Swish(Formula):
    """`Swish` is ``swish(x - c - x0) - swish(-x0)``, ``swish(y) = y*sigma(y)``, on ``[a, b]``.

    ``sigma`` is the logistic function. Swish, also called SiLU, is a line ``y`` on the right, has a minimum of -0.278
    at ``y = -1.278``, and approaches 0 from below on the left, as ``y*e^y``, an exponential tail. Swish's ``beta``, as
    in ``y*sigma(beta*y)``, is left out; the category docstring gives the reason.

    - ``x0`` is the location of swish's origin, relative to the root. For ``x0 < 0`` the root lies on the rising part,
      toward the line. For ``x0 > 0`` the level ``swish(-x0)`` is negative, so the function has a 2nd root: between the
      minimum and the origin when the root lies left of the minimum, and left of the minimum otherwise. A tuple is valid
      only when, at ``c = 0``, its interval leaves that 2nd root out.
    - ``a`` and ``b`` are the bounds of the interval.

    ``c`` shifts x, so the root lies at ``x = c``.

    With ``u = x - c`` and ``y_root = -x0``, the function is computed as
    ``sigma(y_root + u)*(u - y_root*sigma(-y_root)*expm1(-u))``, which equals ``swish(u - x0) - swish(-x0)``.
    Subtracting the 2 values of swish would cancel their leading digits next to the root.

    References:
        - Ramachandran, P., Zoph, B. and Le, Q. V. (2017). Searching for activation functions. arXiv preprint
          1710.05941. https://doi.org/10.48550/arXiv.1710.05941
        - Elfwing, S., Uchibe, E. and Doya, K. (2018). Sigmoid-weighted linear units for neural network function
          approximation in reinforcement learning. Neural Networks 107, 3-11.
          https://doi.org/10.1016/j.neunet.2017.12.012
    """

    number = (2, 11, 2)
    name = "Swish"
    stable_id = "rlw0tfv0"
    param_names = ("x0", "a", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, x0: float, a: float, b: float) -> float:
        """Evaluate ``swish(u - x0) - swish(-x0)`` as ``sigma(y_root + u)*(u - y_root*sigma(-y_root)*expm1(-u))``."""
        u = x - c
        y_root = -x0
        return logistic(y_root + u) * (u - y_root * logistic(-y_root) * math.expm1(-u))

    def interval_bounds(self, x0: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 3 recipes of `activation_recipes`."""
        return activation_recipes(
            remarks=(
                EASIER_FURTHER_OUT_REMARK,
                HARDER_WHEN_WIDER_REMARK,
                HARDER_WHEN_WIDER_TO_THE_LEFT_REMARK,
            ),
        )

    def is_param_tuple_valid(self, x0: float, a: float, b: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not a < 0.0 < b:
            return False
        else:
            value_at_a = self.parametrized_fun(a, 0.0, x0, a, b)
            value_at_b = self.parametrized_fun(b, 0.0, x0, a, b)
            return value_at_a < 0.0 < value_at_b or value_at_b < 0.0 < value_at_a

    test_cases = (
        FormulaTestCase.value(params={"x0": -1.0, "a": -1.0, "b": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root, at c
        FormulaTestCase.value(params={"x0": 2.0, "a": -1.0, "b": 1.0}, x=0.5, c=0.5, expected=0.0),
        # swish(1) - swish(0) = sigma(1)
        FormulaTestCase.value(
            params={"x0": 0.0, "a": -1.0, "b": 2.0}, x=1.0, c=0.0, expected=1.0 / (1.0 + math.exp(-1.0)), rtol=1e-14
        ),
        # swish(-1.25) - swish(-1), with x0 = 1 and x - c = -0.25, between the root and the minimum
        FormulaTestCase.value(
            params={"x0": 1.0, "a": -0.5, "b": 1.0},
            x=0.0,
            c=0.25,
            expected=-1.25 / (1.0 + math.exp(1.25)) + 1.0 / (1.0 + math.exp(1.0)),
            rtol=1e-12,
        ),
        FormulaTestCase.invalid(params={"x0": 0.0, "a": -1.0, "b": 0.0}),
        # x0 = 1: the 2nd root lies at about x = -0.6, inside [-1, 2]
        FormulaTestCase.invalid(params={"x0": 1.0, "a": -1.0, "b": 2.0}),
        FormulaTestCase.interval_bounds(params={"x0": 0.0, "a": -2.0, "b": 5.0}, expected=(-2.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SwishPresentation(FormulaPresentation, formula=Swish):
    """This class declares what a reader sees of `Swish`."""

    param_presentations = (
        ParamPresentation(
            "x0", latex_symbol="x_0", meaning="The location of the origin of swish, relative to the root."
        ),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{y_r}", r"-\param{x0}"),
    )
    expression = (
        r"\logistic{\tmp{y_r} + \tmp{u}} \left(\tmp{u} - \tmp{y_r} \logistic{-\tmp{y_r}} "
        r"(e^{-\tmp{u}} - 1)\right)"
    )
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"Swish, a line on the right and an exponential tail with a minimum on the left, with the root on the "
        r"line, in the tail or at the origin."
    )
    notes = (
        r"The expression equals $$\operatorname{swish}(\tmp{u} - \param{x0}) - \operatorname{swish}(-\param{x0}),"
        r"$$ with $\operatorname{swish}(\x) = \x \logistic{\x}$.",
        r"Subtracting the 2 values of swish would lose every digit next to the root. The expression avoids that "
        r"subtraction: the difference equals $\tmp{u} \logistic{\tmp{y_r} + \tmp{u}} + \tmp{y_r} "
        r"(\logistic{\tmp{y_r} + \tmp{u}} - \logistic{\tmp{y_r}})$, and the expression writes the difference "
        r"of the 2 values of $\logistic{\x}$ as $$\logistic{\tmp{y_r} + \tmp{u}} - \logistic{\tmp{y_r}} = "
        r"-\logistic{\tmp{y_r} + \tmp{u}} \logistic{\tmp{y_r}} e^{-\tmp{y_r}} (e^{-\tmp{u}} - 1),$$ with "
        r"$\logistic{\tmp{y_r}} e^{-\tmp{y_r}} = \logistic{-\tmp{y_r}}$.",
        r"The factor $e^{-\tmp{u}} - 1$ is computed by $\operatorname{expm1}$, not by subtracting 1 from a value "
        r"close to 1, so it keeps full precision next to the root; $\logistic{\x}$ is computed from the exponential "
        r"of an argument of at most 0, so it never overflows.",
    )
    param_conditions = (
        r"$\param{a} < 0 < \param{b}$",
        r"$f(\param{a}, 0)$ and $f(\param{b}, 0)$ have opposite signs, so that the interval leaves out the 2nd "
        r"root that the function has for $\param{x0} > 0$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
