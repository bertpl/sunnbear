"""This formula is softplus minus its value at the root, ``softplus(x - c - x0) - softplus(-x0)``."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import softplus_difference

from .helpers import EASIER_FURTHER_OUT_REMARK, HARDER_WHEN_WIDER_REMARK, activation_recipes


class Softplus(Formula):
    """`Softplus` is ``softplus(x - c - x0) - softplus(-x0)``, ``softplus(y) = log(1 + e^y)``, on ``[a, b]``.

    Softplus increases and is convex: an exponential ``e^y`` on the left and a line ``y`` on the right. Because it
    increases, the function has exactly 1 root for every ``x0``. Its ``beta``, as in ``log(1 + e^(beta*y))/beta``, is
    left out; the category docstring gives the reason.

    - ``x0`` is the location of softplus's origin, relative to the root. For ``x0 < 0`` the root lies toward the line,
      for ``x0 > 0`` in the exponential left tail.
    - ``a`` and ``b`` are the bounds of the interval.

    ``c`` shifts x, so the root lies at ``x = c``.

    The function is `softplus_difference` of ``-x0`` and ``u = x - c``, which keeps full precision next to the root.

    References:
        - Dugas, C., Bengio, Y., Belisle, F., Nadeau, C. and Garcia, R. (2001). Incorporating second-order functional
          knowledge for better option pricing. Advances in Neural Information Processing Systems 13, 472-478.
    """

    number = (2, 11, 3)
    name = "Softplus"
    stable_id = "iphoimd4"
    param_names = ("x0", "a", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, x0: float, a: float, b: float) -> float:
        """Evaluate ``softplus(u - x0) - softplus(-x0)``, with ``u = x - c``, by `softplus_difference`."""
        return softplus_difference(-x0, x - c)

    def interval_bounds(self, x0: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 3 recipes of `activation_recipes`.

        The recipes with the root left of the origin and at it hold fewer tuples, because the benchmark suites pick
        those candidates far less often than a random draw within each difficulty bin would.
        """
        return activation_recipes(
            n_tuples_left_of_origin=150,
            n_tuples_at_origin=63,
            remarks=(
                EASIER_FURTHER_OUT_REMARK,
                HARDER_WHEN_WIDER_REMARK,
                HARDER_WHEN_WIDER_REMARK,
            ),
        )

    def is_param_tuple_valid(self, x0: float, a: float, b: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return a < 0.0 < b

    test_cases = (
        FormulaTestCase.value(params={"x0": -1.0, "a": -1.0, "b": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root, at c
        FormulaTestCase.value(params={"x0": 2.0, "a": -1.0, "b": 1.0}, x=0.5, c=0.5, expected=0.0),
        # softplus(1) - softplus(0) = log((1 + e)/2)
        FormulaTestCase.value(
            params={"x0": 0.0, "a": -1.0, "b": 2.0}, x=1.0, c=0.0, expected=math.log((1.0 + math.e) / 2.0), rtol=1e-14
        ),
        # softplus(-30) - softplus(10), with x0 = -10 and x - c = -40: the branch that subtracts the 2 values
        FormulaTestCase.value(
            params={"x0": -10.0, "a": -50.0, "b": 1.0},
            x=-39.5,
            c=0.5,
            expected=math.log1p(math.exp(-30.0)) - (10.0 + math.log1p(math.exp(-10.0))),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"x0": 0.0, "a": -1.0, "b": 0.0}),
        FormulaTestCase.interval_bounds(params={"x0": 0.0, "a": -2.0, "b": 5.0}, expected=(-2.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SoftplusPresentation(FormulaPresentation, formula=Softplus):
    """This class declares what a reader sees of `Softplus`."""

    param_presentations = (
        ParamPresentation(
            "x0", latex_symbol="x_0", meaning="The location of the origin of softplus, relative to the root."
        ),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{y_r}", r"-\param{x0}"),
    )
    expression = r"\ln(1 + \logistic{\tmp{y_r}} (e^{\tmp{u}} - 1))"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"Softplus, an exponential on the left and a line on the right, with the root on the line, in the "
        r"exponential or in the bend between them."
    )
    notes = (
        r"The expression equals $$\operatorname{softplus}(\tmp{u} - \param{x0}) - "
        r"\operatorname{softplus}(-\param{x0}),$$ with $\operatorname{softplus}(\x) = \ln(1 + e^{\x})$.",
        r"Subtracting the 2 values of softplus would lose every digit next to the root. In the expression, "
        r"$e^{\tmp{u}} - 1$ is computed by $\operatorname{expm1}$, not by subtracting 1 from a value close to 1, "
        r"and $\ln(1 + \dots)$ by $\operatorname{log1p}$, not by adding 1 to a small value, so the expression "
        r"keeps full precision next to the root.",
        r"Where $\logistic{\tmp{y_r}} (e^{\tmp{u}} - 1) < -1/2$, far left of the root, the logarithm's argument "
        r"nears 0 and would lose precision; there the 2 values of softplus are subtracted directly instead, "
        r"because they then differ by more than $\ln(2)$. In that branch, each value of softplus is computed as "
        r"$\max(\x, 0) + \ln(1 + e^{-|\x|})$; that form and $\logistic{\x}$ both use the exponential of an argument "
        r"of at most 0, so neither overflows.",
    )
    param_conditions = (r"$\param{a} < 0 < \param{b}$",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
