"""This formula is the generalized extreme value quantile function minus the mean of its values at the bounds."""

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
from sunnbear._core.utils.math_functions import (
    generalized_extreme_value_quantile,
    generalized_extreme_value_quantile_of_complement,
)

from .helpers import ROOT_WHERE_QUANTILE_IS_MEAN_OF_BOUND_VALUES_NOTE

# With an upper bound at 1, the root lies about ``2^(1/xi)*|log(d1)|`` from that bound, which is about 2^-40 at this
# `xi`. Closer to 0, hardly any float would lie between them, so f would jump at its root in float64.
_HIGHEST_XI_AT_D2_0 = -0.025


class GeneralizedExtremeValueQuantileFunctionParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `GeneralizedExtremeValueQuantileFunction`."""

    XI_IS_AT_MOST_3 = (
        r"$\param{xi} \le 3$, because for a larger $\param{xi}$, the values of $f$ next to the pole at 1 exceed every "
        r"value of $\c$ that the search for the range of $\c$ tries"
    )
    AT_D2_0_ROOT_IS_AWAY_FROM_UPPER_BOUND = (
        r"for $\param{xi} < 0$ and $\param{d2} = 0$, $\param{xi} \le -0.025$, because the root lies about "
        r"$2^{1 / \param{xi}} |\ln(\param{d1})|$ from the upper bound, so for a $\param{xi}$ closer to 0, hardly any "
        "float lies between them"
    )
    LOWER_BOUND_LIES_BELOW_UPPER_BOUND = r"$\param{d1} + \param{d2} < 1$"
    FUNCTION_IS_FINITE_AT_LOWER_BOUND = (
        r"$\param{d1} > 0$, or $\param{d1} = 0$ for $\param{xi} > 0$, because for any other $\param{xi}$, $\fn{Q}$ is "
        "infinite at 0"
    )
    FUNCTION_IS_FINITE_AT_UPPER_BOUND = (
        r"$\param{d2} \ge 2^{-53}$, so that the upper bound does not round to 1, or $\param{d2} = 0$ for "
        r"$\param{xi} < 0$, because for any other $\param{xi}$, $\fn{Q}$ is infinite at 1"
    )


class GeneralizedExtremeValueQuantileFunction(Formula):
    """`GeneralizedExtremeValueQuantileFunction` is ``Q(x) - m + c`` on ``[d1, 1 - d2]``.

    ``Q(x) = ((-log(x))^-xi - 1)/xi`` is the inverse of the CDF of the generalized extreme value distribution,
    ``exp(-(1 + xi*y)^(-1/xi))``. It increases over its whole domain, and ``m = (Q(d1) + Q(1 - d2))/2`` is the mean of
    its values at the bounds.

    - ``xi`` is the shape of ``Q``, at most 3, which decides at which ends of its domain ``Q`` is infinite:

      - For ``xi > 0``, ``Q`` has a pole at ``x = 1``, next to which it is about ``(1 - x)^-xi/xi``. At ``x = 0``, it is
        ``-1/xi``, and its slope is infinite.
      - For ``xi = 0``, ``Q`` is its limit ``-log(-log(x))``, which is -infinity at ``x = 0`` and infinity at ``x = 1``.
      - For ``xi < 0``, ``Q`` is -infinity at ``x = 0``. At ``x = 1``, it is ``-1/xi``, and its slope there is infinite
        for ``xi > -1``, 1 for ``xi = -1``, and 0 for ``xi < -1``.

    - ``d1`` is the distance from 0 to the lower bound. It may be 0 only for a positive ``xi``.
    - ``d2`` is the distance from the upper bound to 1. It may be 0 only for an ``xi`` of at most
      `_HIGHEST_XI_AT_D2_0`. Otherwise, it is at least 2^-53, because ``1 - 2^-53`` is the largest float64 below 1.

    ``d1 + d2`` is below 1, so that the interval is not empty.

    ``c`` adds to the function value, so the root lies where ``Q(x) = m - c``.

    References:
        - Jenkinson, A. F. (1955), "The frequency distribution of the annual maximum (or minimum) values of
          meteorological elements", Quarterly Journal of the Royal Meteorological Society 81(348), 158-171, for the
          distribution. https://doi.org/10.1002/qj.49708134804
    """

    number = (2, 10, 5)
    name = "Generalized extreme value quantile function"
    stable_id = "nfkxb6y5"
    param_names = ("xi", "d1", "d2")
    param_conditions = (GeneralizedExtremeValueQuantileFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, xi: float, d1: float, d2: float) -> float:
        """Evaluate ``Q(x) - (Q(d1) + Q(1 - d2))/2 + c``.

        ``Q(1 - d2)`` is computed from ``d2``, because the rounding of ``1 - d2`` drops digits of ``d2``.
        """
        value_at_lower_bound = generalized_extreme_value_quantile(d1, xi)
        value_at_upper_bound = generalized_extreme_value_quantile_of_complement(d2, xi)
        return generalized_extreme_value_quantile(x, xi) - 0.5 * (value_at_lower_bound + value_at_upper_bound) + c

    def interval_bounds(self, xi: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[d1, 1 - d2]``."""
        return (d1, 1.0 - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: an upper bound close to 1, a lower bound at 0, and an upper bound at 1.

        - An upper bound close to 1, where ``Q`` is infinite: ``xi`` from 0 to 3, with both bounds at a distance of
          2^-30 to 1/2 from 0 and 1.

          The range of ``d2`` stops at 2^-30, because closer to the pole, the function values for the largest ``xi``
          exceed every value of ``c`` that the search for the c-range tries.
        - A lower bound at 0, where ``Q`` is finite: ``xi`` from 0 to 3, and ``d2`` from 2^-30 to 1/2.
          `check_param_tuple_validity` drops the tuples with ``xi = 0``, where ``Q`` is -infinity at 0.
        - An upper bound at 1, where ``Q`` is finite: ``xi`` from -10 to -10^-1.5, and ``d1`` from 2^-50 to 1/2. The
          values of ``xi`` lie closer together near 0. They stop shortly before `_HIGHEST_XI_AT_D2_0`.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("xi", 0.0, 3.0, 0.1),
                    ParamAxis("d1", -30.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -30.0, -1.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The function goes to infinity at 1, and some of the intervals end extremely close to 1. The "
                    "closer an interval ends to 1, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("xi", 0.0, 3.0, 0.05),
                    ParamAxis("d1", 0.0, 0.0, 1.0),
                    ParamAxis("d2", -30.0, -1.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The function has a pole at 1, and the interval starts exactly at 0, where the function is finite "
                    "and its slope is infinite."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("xi", -1.5, 1.0, 0.05, ParamNotation.NEG_POW10),
                    ParamAxis("d1", -50.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", 0.0, 0.0, 1.0),
                ),
                n_tuples=130,
                summary=(
                    "The function goes to minus infinity at 0, and the interval ends exactly at 1, where the function "
                    "is finite. The closer the shape to 0, the closer the root lies to that bound."
                ),
            ),
        )

    def check_param_tuple_validity(self, xi: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GeneralizedExtremeValueQuantileFunctionParamConditions
        if not xi <= 3.0:
            return ParamTupleValidity.new_invalid(conditions.XI_IS_AT_MOST_3)
        elif not d1 < 1.0 - d2:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_LIES_BELOW_UPPER_BOUND)
        elif not (d1 > 0.0 or (d1 == 0.0 and xi > 0.0)):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_FINITE_AT_LOWER_BOUND)
        elif not (d2 >= 2.0**-53 or (d2 == 0.0 and xi < 0.0)):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_FINITE_AT_UPPER_BOUND)
        elif d2 == 0.0 and not xi <= _HIGHEST_XI_AT_D2_0:
            return ParamTupleValidity.new_invalid(conditions.AT_D2_0_ROOT_IS_AWAY_FROM_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at xi = 1, Q(x) = -1/log(x) - 1, so Q(0) = -1, Q(1/4) = 1/(2*log(2)) - 1 and Q(1/2) = 1/log(2) - 1
        FormulaTestCase.value(params={"xi": 1.0, "d1": 0.0, "d2": 0.5}, x=0.0, c=0.0, expected=-0.5 / math.log(2.0)),
        FormulaTestCase.value(params={"xi": 1.0, "d1": 0.0, "d2": 0.5}, x=0.25, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"xi": 1.0, "d1": 0.0, "d2": 0.5}, x=0.5, c=0.0, expected=0.5 / math.log(2.0)),
        FormulaTestCase.value(params={"xi": 1.0, "d1": 0.0, "d2": 0.5}, x=0.25, c=0.5, expected=0.5),
        # at xi = 2, Q(x) = (1/log(x)^2 - 1)/2
        FormulaTestCase.value(
            params={"xi": 2.0, "d1": 0.25, "d2": 0.5}, x=0.5, c=0.0, expected=0.1875 / math.log(2.0) ** 2
        ),
        # at xi = -1, Q(x) = 1 + log(x)
        FormulaTestCase.value(params={"xi": -1.0, "d1": 0.25, "d2": 0.0}, x=0.25, c=0.0, expected=-math.log(2.0)),
        FormulaTestCase.value(params={"xi": -1.0, "d1": 0.25, "d2": 0.0}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"xi": -1.0, "d1": 0.25, "d2": 0.0}, x=1.0, c=0.0, expected=math.log(2.0)),
        # at xi = 0, Q(x) = -log(-log(x)), so Q(1/2) - Q(1/4) = log(2)
        FormulaTestCase.value(params={"xi": 0.0, "d1": 0.25, "d2": 0.5}, x=0.25, c=0.0, expected=-0.5 * math.log(2.0)),
        FormulaTestCase.value(params={"xi": 0.0, "d1": 0.25, "d2": 0.5}, x=0.5, c=0.0, expected=0.5 * math.log(2.0)),
        FormulaTestCase.invalid(params={"xi": 3.1, "d1": 0.25, "d2": 0.25}),
        FormulaTestCase.invalid(params={"xi": 1.0, "d1": -0.25, "d2": 0.25}),
        FormulaTestCase.invalid(params={"xi": 0.0, "d1": 0.0, "d2": 0.25}),  # Q is -infinity at the lower bound
        FormulaTestCase.invalid(params={"xi": -1.0, "d1": 0.0, "d2": 0.25}),  # Q is -infinity at the lower bound
        FormulaTestCase.invalid(params={"xi": -1.0, "d1": 0.25, "d2": -0.25}),
        FormulaTestCase.invalid(params={"xi": 0.0, "d1": 0.25, "d2": 0.0}),  # Q is infinity at the upper bound
        FormulaTestCase.invalid(params={"xi": 1.0, "d1": 0.25, "d2": 0.0}),  # the upper bound on the pole
        FormulaTestCase.invalid(params={"xi": -0.02, "d1": 0.25, "d2": 0.0}),  # the root too close to the upper bound
        FormulaTestCase.invalid(params={"xi": 1.0, "d1": 0.25, "d2": 2.0**-54}),  # 1 - d2 rounds to 1
        FormulaTestCase.invalid(params={"xi": 1.0, "d1": 0.5, "d2": 0.5}),  # an empty interval
        FormulaTestCase.interval_bounds(params={"xi": 1.0, "d1": 0.125, "d2": 0.25}, expected=(0.125, 0.75)),
        FormulaTestCase.interval_bounds(params={"xi": -1.0, "d1": 0.125, "d2": 0.0}, expected=(0.125, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GeneralizedExtremeValueQuantileFunctionPresentation(
    FormulaPresentation, formula=GeneralizedExtremeValueQuantileFunction
):
    """This class declares what a reader sees of `GeneralizedExtremeValueQuantileFunction`."""

    param_presentations = (
        ParamPresentation(
            "xi",
            latex_symbol=r"\xi",
            meaning=(
                "The shape. Above 0, the function has a pole at 1 and is finite at 0. Below 0, it goes to minus "
                "infinity at 0 and is finite at 1. For a shape of 0, it is infinite at both ends of its domain."
            ),
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from 0 to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the upper bound to 1."),
    )
    definitions = (
        (
            r"\fn{Q}(\x)",
            r"\begin{cases} \frac{(-\ln(\x))^{-\param{xi}} - 1}{\param{xi}} & \text{if } \param{xi} \ne 0 \\ "
            r"-\ln(-\ln(\x)) & \text{otherwise} \end{cases}",
        ),
        (r"\tmp{m}", r"\frac{\fn{Q}(\param{d1}) + \fn{Q}(1 - \param{d2})}{2}"),
    )
    expression = r"\fn{Q}(\x) - \tmp{m} + \c"
    interval = r"[\param{d1}, 1 - \param{d2}]"
    summary = (
        "The quantile function of the generalized extreme value distribution, with 1 root. Depending on its shape, it "
        "is infinite at 1, at 0 or at both ends of its domain."
    )
    notes = (
        r"$\fn{Q}$ is the inverse of $e^{-(1 + \param{xi} \x)^{-1 / \param{xi}}}$, the cumulative distribution "
        "function of the generalized extreme value distribution, which describes the largest of many values, such as "
        r"the highest flood of a year. At $\param{xi} = 0$, that cumulative distribution function is its limit "
        r"$e^{-e^{-\x}}$.",
        r"For $\param{xi} \ne 0$, $\fn{Q}$ is finite at 1 end of its domain, where it equals $-\frac{1}{\param{xi}}$: "
        r"at 0 for $\param{xi} > 0$, and at 1 for $\param{xi} < 0$. The interval may include that end.",
        ROOT_WHERE_QUANTILE_IS_MEAN_OF_BOUND_VALUES_NOTE,
        r"For each $\c$, the root is another point of the curve of $\fn{Q}$: the point at which "
        r"$\fn{Q}(\x) = \tmp{m} - \c$.",
        r"For $\param{xi} > 0$, the upper bound stays at least $2^{-30}$ away from the pole at 1. Closer to it, the "
        r"function values for the largest $\param{xi}$ exceed every value of $\c$ that the search for the range of "
        r"$\c$ tries.",
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
