"""This formula is the Gumbel quantile function minus the mean of its values at the bounds, plus ``c``."""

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
from sunnbear._core.utils.math_functions import gumbel_quantile

from .helpers import ROOT_WHERE_QUANTILE_IS_MEAN_OF_BOUND_VALUES_NOTE


class GumbelQuantileFunctionParamConditions(ParamConditionsEnum):
    """`GumbelQuantileFunctionParamConditions` holds the conditions on the parameters of `GumbelQuantileFunction`."""

    LOWER_BOUND_LIES_BETWEEN_0_AND_UPPER_BOUND = r"$\param{d1} > 0$ and $\param{d1} + \param{d2} < 1$"
    UPPER_BOUND_DOES_NOT_ROUND_TO_1 = r"$\param{d2} \ge 2^{-53}$, so that the upper bound does not round to 1"


class GumbelQuantileFunction(Formula):
    """`GumbelQuantileFunction` is ``Q(x) - m + c`` on ``[d1, 1 - d2]``, with ``m = (Q(d1) + Q(1 - d2))/2``.

    ``Q(x) = -log(-log(x))`` is the inverse of the CDF of the Gumbel distribution, ``exp(-exp(-y))``. It increases from
    -infinity at 0 to infinity at 1, and its 2 ends differ:

    - next to 1, ``Q(x)`` is about ``-log(1 - x)``, so it goes to infinity as a logarithm does;
    - next to 0, ``Q`` is the logarithm of a logarithm, so it falls far more slowly: ``Q(2^-1000)`` is only about -6.5.

    The parameters set the interval:

    - ``d1`` is the distance from 0 to the lower bound. It is above 0, because ``Q`` is -infinity at 0.
    - ``d2`` is the distance from the upper bound to 1. It is at least 2^-53, because ``1 - 2^-53`` is the largest
      float64 below 1; ``d1`` can be far smaller.

    ``d1 + d2`` is below 1, so that the interval is not empty.

    ``c`` adds to the function value, so the root lies where ``Q(x) = m - c``.

    References:
        - Gumbel, E. J. (1941), "The Return Period of Flood Flows", The Annals of Mathematical Statistics 12(2),
          163-190, for the distribution. https://doi.org/10.1214/aoms/1177731747
    """

    number = (2, 10, 3)
    name = "Gumbel quantile function"
    stable_id = "u709bzk4"
    param_names = ("d1", "d2")
    param_conditions = (GumbelQuantileFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d1: float, d2: float) -> float:
        """Evaluate ``Q(x) - (Q(d1) + Q(1 - d2))/2 + c``."""
        return gumbel_quantile(x) - 0.5 * (gumbel_quantile(d1) + gumbel_quantile(1.0 - d2)) + c

    def interval_bounds(self, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[d1, 1 - d2]``."""
        return (d1, 1.0 - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the middle, an upper bound extremely close to 1, and a lower bound extremely close to 0.

        - The middle: both bounds at a distance of 2^-30 to 1/4 from 0 and 1.
        - Extremely close to 1: ``d2`` from 2^-50 to 2^-30, and ``d1`` from 2^-30 to 1/2.
        - Extremely close to 0: ``d1`` from 2^-1000 to 2^-50, and ``d2`` from 2^-50 to 1/2. The smallest ``d1`` is
          close to 2^-1022, the smallest normal float64.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d1", -30.0, -2.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -30.0, -2.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary="The interval holds the middle of the function and stays clear of its extreme ends.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d1", -30.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -50.0, -30.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=90,
                summary="The upper bound lies extremely close to 1, where the function is steep.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d1", -1000.0, -50.0, 10.0, ParamNotation.POW2),
                    ParamAxis("d2", -50.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=("The lower bound lies extremely close to 0, where the function falls only extremely slowly."),
            ),
        )

    def check_param_tuple_validity(self, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GumbelQuantileFunctionParamConditions
        if not (d1 > 0.0 and d1 < 1.0 - d2):
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_LIES_BETWEEN_0_AND_UPPER_BOUND)
        elif not d2 >= 2.0**-53:
            return ParamTupleValidity.new_invalid(conditions.UPPER_BOUND_DOES_NOT_ROUND_TO_1)
        else:
            return ParamTupleValidity.new_valid()

    # Q(2^-n) is -log(n*log(2)), so Q(1/2) - Q(2^-n) is log(n)
    test_cases = (
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.5}, x=0.25, c=0.0, expected=-0.5 * math.log(2.0)),
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.5}, x=0.5, c=0.0, expected=0.5 * math.log(2.0)),
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.5}, x=2.0 ** -math.sqrt(2.0), c=0.0, expected=0.0),
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.5}, x=0.5, c=0.5, expected=0.5 + 0.5 * math.log(2.0)),
        FormulaTestCase.value(params={"d1": 2.0**-1000, "d2": 0.5}, x=0.5, c=0.0, expected=0.5 * math.log(1000.0)),
        FormulaTestCase.invalid(params={"d1": 0.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"d1": 0.25, "d2": 0.0}),
        FormulaTestCase.invalid(params={"d1": 0.25, "d2": 2.0**-54}),  # 1 - d2 rounds to 1
        FormulaTestCase.invalid(params={"d1": 0.5, "d2": 0.5}),  # an empty interval
        FormulaTestCase.interval_bounds(params={"d1": 0.125, "d2": 0.25}, expected=(0.125, 0.75)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GumbelQuantileFunctionPresentation(FormulaPresentation, formula=GumbelQuantileFunction):
    """This class declares what a reader sees of `GumbelQuantileFunction`."""

    param_presentations = (
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from 0 to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the upper bound to 1."),
    )
    definitions = (
        (r"\fn{Q}(\x)", r"-\ln(-\ln(\x))"),
        (r"\tmp{m}", r"\frac{\fn{Q}(\param{d1}) + \fn{Q}(1 - \param{d2})}{2}"),
    )
    expression = r"\fn{Q}(\x) - \tmp{m} + \c"
    interval = r"[\param{d1}, 1 - \param{d2}]"
    summary = (
        "The Gumbel quantile function, with 1 root. It goes to infinity at 1 as a logarithm does, and falls far more "
        "slowly toward its pole at 0."
    )
    notes = (
        r"$\fn{Q}$ is the inverse of $e^{-e^{-\x}}$, the cumulative distribution function of the Gumbel distribution, "
        "which describes the largest of many values, such as the highest flood of a year.",
        r"Next to 1, $\fn{Q}(\x)$ is about $-\ln(1 - \x)$. Next to 0, it is the logarithm of a logarithm, so "
        r"$\fn{Q}(2^{-1000})$ is only about $-6.5$.",
        ROOT_WHERE_QUANTILE_IS_MEAN_OF_BOUND_VALUES_NOTE,
        r"For each $\c$, the root is another point of the curve of $\fn{Q}$: the point at which "
        r"$\fn{Q}(\x) = \tmp{m} - \c$.",
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
