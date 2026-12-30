"""This formula is Tukey's lambda quantile function ``Q`` minus the mean of its values at the bounds, plus ``c``.

A tiny linear term is added.
"""

import numba

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE, tiny_linear_term

from .helpers import ROOT_WHERE_QUANTILE_IS_MEAN_OF_BOUND_VALUES_NOTE


class TukeyLambdaQuantileFunctionParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `TukeyLambdaQuantileFunction`."""

    LAMBDA_IS_NOT_0_1_OR_2 = (
        r"$\param{lambda_}$ is not 0, where $\fn{Q}$ is undefined, and not 1 or 2, where $\fn{Q}$ is a line"
    )
    DISTANCES_ARE_NOT_NEGATIVE_AND_LOWER_BOUND_LIES_BELOW_UPPER_BOUND = (
        r"$\param{d1} \ge 0$, $\param{d2} \ge 0$ and $\param{d1} + \param{d2} < 1$"
    )
    AT_NEGATIVE_LAMBDA_NO_BOUND_LIES_ON_POLE = (
        r"for $\param{lambda_} < 0$, $\param{d1} > 0$ and $\param{d2} \ge 2^{-53}$, so that no bound lies on a "
        r"pole; $1 - 2^{-53}$ is the last float before 1"
    )


class TukeyLambdaQuantileFunction(Formula):
    """`TukeyLambdaQuantileFunction` is ``Q(x) - m + c`` on ``[d1, 1 - d2]``, with ``m = (Q(d1) + Q(1 - d2))/2``.

    ``Q(x) = (x^lambda - (1 - x)^lambda)/lambda`` is the quantile function of Tukey's lambda distribution. It increases
    over its whole domain ``[0, 1]`` and is odd about 1/2, where it is 0.

    - ``lambda_`` is the shape of ``Q``, any value other than 0, 1 and 2:

      - below 0, ``Q`` has a pole at 0 and at 1;
      - between 0 and 1, ``Q`` has a vertical tangent at 0 and at 1;
      - between 1 and 2, ``Q`` is steepest in the middle, and stays close to a line;
      - above 2, ``Q`` is flat in the middle, and a larger ``lambda_`` makes it flatter.

      At 1 and 2, ``Q`` is a line; at 0, its limit is the logit ``log(x/(1 - x))``, which the formula leaves out.
    - ``d1`` is the distance from 0 to the lower bound.
    - ``d2`` is the distance from the upper bound to 1. For a negative ``lambda_``, it is at least 2^-53, because
      ``1 - 2^-53`` is the largest float64 below 1.

    A bound may lie on 0 or 1 only for a positive ``lambda_``, because for a negative ``lambda_``, ``Q`` has a pole at 0
    and at 1. ``d1 + d2`` is below 1, so that the interval is not empty.

    ``c`` adds to the function value, so the root lies where ``Q(x) = m - c``.

    For a ``lambda_`` above about 2^10.1, ``(1/2)^lambda_`` underflows, so ``Q`` is exactly 0 on a band around 1/2.
    `tiny_linear_term`, ``TINY_LINEAR_TERM_SLOPE*(x - 1/2)``, keeps the function from being exactly 0 there.

    References:
        - Joiner, B. L. and Rosenblatt, J. R. (1971), "Some Properties of the Range in Samples from Tukey's Symmetric
          Lambda Distributions", Journal of the American Statistical Association 66(334), 394-399.
          https://doi.org/10.1080/01621459.1971.10482275
    """

    number = (2, 10, 1)
    name = "Tukey lambda quantile function"
    stable_id = "vqp7zabh"
    param_names = ("lambda_", "d1", "d2")
    param_conditions = (TukeyLambdaQuantileFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, lambda_: float, d1: float, d2: float) -> float:
        """Evaluate ``Q(x) - (Q(d1) + Q(1 - d2))/2 + c``, plus the tiny linear term."""
        value_at_lower_bound = _tukey_lambda_quantile(d1, 1.0 - d1, lambda_)
        value_at_upper_bound = _tukey_lambda_quantile(1.0 - d2, d2, lambda_)
        mean_of_bound_values = 0.5 * (value_at_lower_bound + value_at_upper_bound)
        return _tukey_lambda_quantile(x, 1.0 - x, lambda_) - mean_of_bound_values + c + tiny_linear_term(x - 0.5)

    def interval_bounds(self, lambda_: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[d1, 1 - d2]``."""
        return (d1, 1.0 - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: vertical tangents at both ends, a flat middle, and poles at both ends.

        - Vertical tangents: ``lambda_`` from 0.05 to 0.95, with both bounds at a distance of 2^-52 to 1/4 from 0 and 1.
        - A flat middle: ``lambda_`` from 2^1.5 to 2^20, on the whole domain ``[0, 1]``. ``Q`` is at most ``1/lambda_``
          in size, so a much larger ``lambda_`` leaves too narrow a range of ``c``: candidate validation rejects 2^22.
        - Poles: ``lambda_`` from -3 to -0.1, with both bounds at a distance of 2^-30 to 1/4 from 0 and 1.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("lambda_", 0.05, 0.95, 0.05),
                    ParamAxis("d1", -52.0, -2.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d2", -52.0, -2.0, 2.0, ParamNotation.POW2),
                ),
                n_tuples=180,
                summary=(
                    "The function has a vertical tangent at both ends of its domain, and some of the intervals start "
                    "or stop extremely close to those ends. The further the function is from a line, the harder the "
                    "test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("lambda_", 1.5, 20.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d1", 0.0, 0.0, 1.0),
                    ParamAxis("d2", 0.0, 0.0, 1.0),
                ),
                summary=(
                    "The function is flat in the middle, up to extremely flat, and steep at both ends. The flatter, "
                    "the harder the test problems. A still flatter function would leave too narrow a range of $c$."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("lambda_", -3.0, -0.1, 0.1),
                    ParamAxis("d1", -30.0, -2.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d2", -30.0, -2.0, 2.0, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The function has a pole just outside each bound. The closer the poles, the harder the test "
                    "problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, lambda_: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = TukeyLambdaQuantileFunctionParamConditions
        if lambda_ in (0.0, 1.0, 2.0):
            return ParamTupleValidity.new_invalid(conditions.LAMBDA_IS_NOT_0_1_OR_2)
        elif not (d1 >= 0.0 and d2 >= 0.0 and d1 < 1.0 - d2):
            return ParamTupleValidity.new_invalid(
                conditions.DISTANCES_ARE_NOT_NEGATIVE_AND_LOWER_BOUND_LIES_BELOW_UPPER_BOUND
            )
        elif lambda_ < 0.0 and not (d1 > 0.0 and d2 >= 2.0**-53):
            return ParamTupleValidity.new_invalid(conditions.AT_NEGATIVE_LAMBDA_NO_BOUND_LIES_ON_POLE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at lambda = 1/2, Q(x) = 2*(sqrt(x) - sqrt(1 - x))
        FormulaTestCase.value(params={"lambda_": 0.5, "d1": 0.0, "d2": 0.0}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"lambda_": 0.5, "d1": 0.0, "d2": 0.0}, x=0.36, c=0.0, expected=-0.4),
        FormulaTestCase.value(params={"lambda_": 0.5, "d1": 0.0, "d2": 0.0}, x=0.0, c=0.5, expected=-1.5),
        # at lambda = 4, Q(x) = (x^4 - (1 - x)^4)/4
        FormulaTestCase.value(params={"lambda_": 4.0, "d1": 0.0, "d2": 0.0}, x=0.75, c=0.0, expected=80.0 / 1024.0),
        # (3/8)^4096 and (5/8)^4096 underflow to 0, so only the tiny linear term is left
        FormulaTestCase.value(
            params={"lambda_": 4096.0, "d1": 0.0, "d2": 0.0},
            x=0.625,
            c=0.0,
            expected=0.125 * TINY_LINEAR_TERM_SLOPE,
            atol=0.0,
        ),
        # at lambda = -1, Q(x) = 1/(1 - x) - 1/x, so Q(1/2) = 0, Q(3/4) = 8/3 and m = 4/3
        FormulaTestCase.value(params={"lambda_": -1.0, "d1": 0.5, "d2": 0.25}, x=0.5, c=0.0, expected=-4.0 / 3.0),
        FormulaTestCase.value(params={"lambda_": -1.0, "d1": 0.5, "d2": 0.25}, x=0.75, c=0.0, expected=4.0 / 3.0),
        FormulaTestCase.value(params={"lambda_": -1.0, "d1": 0.5, "d2": 0.25}, x=0.5, c=4.0 / 3.0, expected=0.0),
        FormulaTestCase.invalid(params={"lambda_": 0.0, "d1": 0.25, "d2": 0.25}),
        FormulaTestCase.invalid(params={"lambda_": 1.0, "d1": 0.25, "d2": 0.25}),  # a line
        FormulaTestCase.invalid(params={"lambda_": 2.0, "d1": 0.25, "d2": 0.25}),  # a line
        FormulaTestCase.invalid(params={"lambda_": 0.5, "d1": -0.25, "d2": 0.25}),
        FormulaTestCase.invalid(params={"lambda_": 0.5, "d1": 0.25, "d2": -0.25}),
        FormulaTestCase.invalid(params={"lambda_": 0.5, "d1": 0.5, "d2": 0.5}),  # an empty interval
        FormulaTestCase.invalid(params={"lambda_": -0.5, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"lambda_": -0.5, "d1": 0.0, "d2": 0.25}),  # the lower bound on a pole
        FormulaTestCase.invalid(params={"lambda_": -0.5, "d1": 0.25, "d2": 0.0}),  # the upper bound on a pole
        FormulaTestCase.interval_bounds(params={"lambda_": 0.5, "d1": 0.125, "d2": 0.25}, expected=(0.125, 0.75)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class TukeyLambdaQuantileFunctionPresentation(FormulaPresentation, formula=TukeyLambdaQuantileFunction):
    """This class declares what a reader sees of `TukeyLambdaQuantileFunction`."""

    param_presentations = (
        ParamPresentation(
            "lambda_",
            latex_symbol=r"\lambda",
            meaning=(
                "The shape of the function. For a value below 0, the function has a pole at both ends of its domain; "
                "for a value between 0 and 1, it has a vertical tangent at both ends; for a value above 2, it is flat "
                "in the middle."
            ),
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from 0 to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the upper bound to 1."),
    )
    definitions = (
        (r"\fn{Q}(\x)", r"\frac{\x^{\param{lambda_}} - (1 - \x)^{\param{lambda_}}}{\param{lambda_}}"),
        (r"\tmp{m}", r"\frac{\fn{Q}(\param{d1}) + \fn{Q}(1 - \param{d2})}{2}"),
    )
    expression = r"\fn{Q}(\x) - \tmp{m} + \c + \tinylinearterm{\x - \frac{1}{2}}"
    interval = r"[\param{d1}, 1 - \param{d2}]"
    summary = (
        "The quantile function of Tukey's lambda distribution, with 1 root. It has a pole or a vertical tangent at "
        "both ends of its domain, or is flat in the middle."
    )
    notes = (
        r"$\fn{Q}$ is the inverse of the cumulative distribution function of Tukey's lambda distribution. It increases "
        r"over its whole domain, and $\fn{Q}(1 - \x) = -\fn{Q}(\x)$.",
        ROOT_WHERE_QUANTILE_IS_MEAN_OF_BOUND_VALUES_NOTE,
        r"For a $\param{lambda_}$ above about $2^{10.1}$, $\left(\frac{1}{2}\right)^{\param{lambda_}}$ underflows, so "
        r"$\fn{Q}$ is exactly 0 around $\x = \frac{1}{2}$. $\tinylinearterm{\x - \frac{1}{2}}$ then keeps $f$ from "
        r"being exactly 0 there.",
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function stands outside the formula's class, because numba compiles no methods.
@numba.njit
def _tukey_lambda_quantile(p: float, q: float, lambda_: float) -> float:
    """Return ``(p^lambda - q^lambda)/lambda``, the quantile at the probability ``p``, with ``q = 1 - p``.

    The caller passes ``q``, because computing a small ``q`` as ``1 - p`` would lose digits.
    """
    return (p**lambda_ - q**lambda_) / lambda_
