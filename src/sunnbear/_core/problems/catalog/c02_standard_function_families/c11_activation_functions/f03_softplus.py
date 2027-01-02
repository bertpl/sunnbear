"""This formula is softplus minus its value at the root, ``softplus(x - c - x0) - softplus(-x0)``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import softplus_difference


class SoftplusParamConditions(ParamConditionsEnum):
    """`SoftplusParamConditions` holds the conditions on the parameters of `Softplus`."""

    A_IS_NEGATIVE_AND_B_IS_POSITIVE = r"$\param{a} < 0 < \param{b}$"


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
    param_conditions = (SoftplusParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, x0: float, a: float, b: float) -> float:
        """Evaluate ``softplus(u - x0) - softplus(-x0)``, with ``u = x - c``, by `softplus_difference`."""
        return softplus_difference(-x0, x - c)

    def interval_bounds(self, x0: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the root on the line, in the exponential left tail, and at the bend between them.

        - On the line: ``x0`` from -10^2 to -10^-1.
        - In the exponential left tail: ``x0`` from 10^-1 to 10^2.
        - At the bend: ``x0 = 0``.

        In each recipe, ``a`` runs from -10^-1 down to -10^12, and ``b`` from 10^-1 to 10^12. ``a`` reaches further out
        here than in `activation_recipes`, the recipes that other activation functions share, because extending the
        interval into the left tail makes the test problems harder.

        The recipes with the root in the left tail and at the bend hold fewer tuples, because the benchmark suites pick
        those candidates far less often than a random draw within each difficulty bin would.
        """
        a_axis = ParamAxis("a", -1.0, 12.0, 0.25, ParamNotation.NEG_POW10)
        b_axis = ParamAxis("b", -1.0, 12.0, 0.25, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(ParamAxis("x0", -1.0, 2.0, 0.05, ParamNotation.NEG_POW10), a_axis, b_axis),
                n_tuples=250,
                summary=(
                    "The root lies on the line right of the bend, from close to the bend to far from it. The further "
                    "from the bend, the easier the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("x0", -1.0, 2.0, 0.05, ParamNotation.POW10), a_axis, b_axis),
                n_tuples=150,
                summary=(
                    "The root lies on the flat side left of the bend, from close to the bend to where the function is "
                    "extremely small. The difficulty levels off far from the bend."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("x0", 0.0, 0.0, 1.0), a_axis, b_axis),
                n_tuples=70,
                summary=(
                    "The root lies at the bend, where the flat side and the line meet. Intervals that reach further on "
                    "both sides are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, x0: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SoftplusParamConditions
        if not a < 0.0 < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_NEGATIVE_AND_B_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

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
        # softplus(1000) - softplus(0), where e^(x - c) overflows
        FormulaTestCase.value(
            params={"x0": 0.0, "a": -1e4, "b": 100.0}, x=100.0, c=-900.0, expected=1000.0 - math.log(2.0), rtol=1e-14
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
    definitions = ((r"\fn{\mathrm{softplus}}(\x)", r"\ln(1 + e^{\x})"),)
    expression = r"\fn{\mathrm{softplus}}(\x - \c - \param{x0}) - \fn{\mathrm{softplus}}(-\param{x0})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"Softplus, an exponential on the left and a line on the right, with the root on the line, in the "
        r"exponential or in the bend between them."
    )
    notes = (
        r"With $u = \x - \c$ and $y_r = -\param{x0}$, $f$ is computed as $$\ln(1 + \logistic{y_r} (e^{u} - 1)).$$ "
        r"Subtracting the 2 values of $\fn{\mathrm{softplus}}$ would lose every digit next to the root.",
        r"In that form, $e^{u} - 1$ is computed by $\operatorname{expm1}$, not by subtracting 1 from a value close to "
        r"1, and $\ln(1 + \dots)$ by $\operatorname{log1p}$, not by adding 1 to a small value, so $f$ keeps full "
        r"precision next to the root.",
        r"Where $\logistic{y_r} (e^{u} - 1) < -1/2$, far left of the root, the logarithm's argument nears 0 and would "
        r"lose precision; there the 2 values of softplus are subtracted directly instead, because they then differ by "
        r"more than $\ln(2)$. In that branch, each value of softplus is computed as $\max(\x, 0) + \ln(1 + "
        r"e^{-|\x|})$; that form and $\logistic{\x}$ both use the exponential of an argument of at most 0, so neither "
        r"overflows.",
        r"Where $u > 700$, far right of the root, $e^{u}$ can overflow. There, $f$ is computed as $$u + \ln(1 + "
        r"e^{-(y_r + u)}) - \ln(1 + e^{-y_r})$$ for $y_r \ge 0$, and as the direct difference of the 2 values of "
        r"softplus for $y_r < 0$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
