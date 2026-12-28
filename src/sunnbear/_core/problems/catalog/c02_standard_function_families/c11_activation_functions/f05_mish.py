"""This formula is Mish minus its value at the root, ``mish(x - c - x0) - mish(-x0)``."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamConditionsEnum, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import softplus, softplus_difference

from .helpers import (
    EASIER_FURTHER_OUT_REMARK,
    HARDER_WHEN_WIDER_REMARK,
    HARDER_WHEN_WIDER_TO_THE_LEFT_REMARK,
    activation_recipes,
)


class MishParamConditions(ParamConditionsEnum):
    """`MishParamConditions` holds the conditions on the parameters of `Mish`."""

    A_IS_NEGATIVE_AND_B_IS_POSITIVE = r"$\param{a} < 0 < \param{b}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$f(\param{a}, 0)$ and $f(\param{b}, 0)$ have opposite signs, so that the interval leaves out the 2nd "
        r"root that the function has for $\param{x0} > 0$"
    )


class Mish(Formula):
    """`Mish` is ``mish(x - c - x0) - mish(-x0)``, ``mish(y) = y*tanh(softplus(y))``, on ``[a, b]``.

    ``softplus(y) = log(1 + e^y)``. Mish is a line ``y`` on the right, has a minimum of -0.309 at ``y = -1.192``, and
    approaches 0 from below on the left, as an exponential tail; its shape is close to swish's.

    - ``x0`` is the location of Mish's origin, relative to the root. For ``x0 < 0`` the root lies on the rising part,
      toward the line. For ``x0 > 0`` the level ``mish(-x0)`` is negative, so the function has a 2nd root: between the
      minimum and the origin when the root lies left of the minimum, and left of the minimum otherwise. A tuple is valid
      only when, at ``c = 0``, its interval leaves that 2nd root out.
    - ``a`` and ``b`` are the bounds of the interval.

    ``c`` shifts x, so the root lies at ``x = c``.

    With ``u = x - c``, ``y_root = -x0``, ``s(y) = softplus(y)`` and ``d = s(y_root + u) - s(y_root)``, the function is
    computed as ``u*tanh(s(y_root + u)) + y_root*sinh(d)/(cosh(s(y_root + u))*cosh(s(y_root)))``, which equals
    ``mish(u - x0) - mish(-x0)``.

    The second term is ``y_root`` times the difference of the 2 values of ``tanh(softplus(.))``, and ``d`` comes from
    `softplus_difference`, without cancellation next to the root.

    References:
        - Misra, D. (2019). Mish: a self regularized non-monotonic activation function. arXiv preprint 1908.08681.
          https://doi.org/10.48550/arXiv.1908.08681
    """

    number = (2, 11, 5)
    name = "Mish"
    stable_id = "y9wjq0s4"
    param_names = ("x0", "a", "b")
    param_conditions = (MishParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, x0: float, a: float, b: float) -> float:
        """Evaluate ``mish(u - x0) - mish(-x0)``, with ``u = x - c``, without cancellation next to the root."""
        u = x - c
        y_root = -x0
        softplus_at_x = softplus(y_root + u)
        softplus_at_root = softplus(y_root)
        d = softplus_difference(y_root, u)
        return u * math.tanh(softplus_at_x) + y_root * math.sinh(d) / (
            math.cosh(softplus_at_x) * math.cosh(softplus_at_root)
        )

    def interval_bounds(self, x0: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 3 recipes of `activation_recipes`.

        The recipe with the root right of the origin holds more tuples, because the benchmark suites pick those
        candidates far more often than a random draw within each difficulty bin would.
        """
        return activation_recipes(
            n_tuples_right_of_origin=325,
            remarks=(
                EASIER_FURTHER_OUT_REMARK,
                HARDER_WHEN_WIDER_REMARK,
                HARDER_WHEN_WIDER_TO_THE_LEFT_REMARK,
            ),
        )

    def check_param_tuple_validity(self, x0: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = MishParamConditions
        if not a < 0.0 < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_NEGATIVE_AND_B_IS_POSITIVE)
        elif not self._has_opposite_signs_at_bounds(x0, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"x0": -1.0, "a": -1.0, "b": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root, at c
        FormulaTestCase.value(params={"x0": 2.0, "a": -1.0, "b": 1.0}, x=0.5, c=0.5, expected=0.0),
        # mish(1) - mish(0) = tanh(log(1 + e))
        FormulaTestCase.value(
            params={"x0": 0.0, "a": -1.0, "b": 2.0}, x=1.0, c=0.0, expected=math.tanh(math.log1p(math.e)), rtol=1e-14
        ),
        # mish(-1.25) - mish(-1), with x0 = 1 and x - c = -0.25, between the root and the minimum
        FormulaTestCase.value(
            params={"x0": 1.0, "a": -0.3, "b": 1.0},
            x=0.0,
            c=0.25,
            expected=-1.25 * math.tanh(math.log1p(math.exp(-1.25))) + math.tanh(math.log1p(math.exp(-1.0))),
            rtol=1e-12,
        ),
        FormulaTestCase.invalid(params={"x0": 0.0, "a": -1.0, "b": 0.0}),
        # x0 = 1: the 2nd root lies at about x = -0.4, inside [-1, 2]
        FormulaTestCase.invalid(params={"x0": 1.0, "a": -1.0, "b": 2.0}),
        FormulaTestCase.interval_bounds(params={"x0": 0.0, "a": -2.0, "b": 5.0}, expected=(-2.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class MishPresentation(FormulaPresentation, formula=Mish):
    """This class declares what a reader sees of `Mish`."""

    param_presentations = (
        ParamPresentation(
            "x0", latex_symbol="x_0", meaning="The location of the origin of Mish, relative to the root."
        ),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = (
        (r"\fn{s}(\x)", r"\ln(1 + e^{\x})"),
        (r"\fn{\mathrm{mish}}(\x)", r"\x \tanh(\fn{s}(\x))"),
    )
    expression = r"\fn{\mathrm{mish}}(\x - \c - \param{x0}) - \fn{\mathrm{mish}}(-\param{x0})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"Mish, a line on the right and an exponential tail with a minimum on the left, with the root on the line, "
        r"in the tail or at the origin."
    )
    notes = (
        r"With $u = \x - \c$ and $y_r = -\param{x0}$, $f$ is computed as $$u \tanh(\fn{s}(y_r + u)) + y_r "
        r"\frac{\sinh(d)}{\cosh(\fn{s}(y_r + u)) \cosh(\fn{s}(y_r))}, \quad d = \fn{s}(y_r + u) - \fn{s}(y_r).$$ "
        r"Subtracting the 2 values of $\fn{\mathrm{mish}}$ would lose every digit next to the root.",
        r"The 2nd term of that form comes from the difference of 2 values of $\tanh$, at $p = \fn{s}(y_r + u)$ and at "
        r"$q = \fn{s}(y_r)$, which is written as $$\tanh(p) - \tanh(q) = \frac{\sinh(p - q)}{\cosh(p) \cosh(q)}.$$",
        r"The difference $d$ of the 2 values of $\fn{s}$ is computed as $$d = \ln\left(1 + \frac{e^{u} - 1}{1 + "
        r"e^{-y_r}}\right),$$ with $e^{u} - 1$ computed by $\operatorname{expm1}$, not by subtracting 1 from a value "
        r"close to 1, and $\ln(1 + \dots)$ by $\operatorname{log1p}$, not by adding 1 to a small value.",
        r"Where the logarithm's argument falls below 1/2, far left of the root, $d$ is the direct difference of the 2 "
        r"values of $\fn{s}$, which then differ by more than $\ln(2)$. $\fn{s}$ is computed as $\max(\x, 0) + \ln(1 + "
        r"e^{-|\x|})$, from the exponential of an argument of at most 0, so it never overflows.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
