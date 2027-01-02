"""This formula is the logit, the logistic quantile function, minus the mean of its values at the bounds, plus ``c``."""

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
from sunnbear._core.utils.math_functions import logit

from .helpers import ROOT_WHERE_QUANTILE_IS_MEAN_OF_BOUND_VALUES_NOTE


class LogitFunctionParamConditions(ParamConditionsEnum):
    """`LogitFunctionParamConditions` holds the conditions on the parameters of `LogitFunction`."""

    LOWER_BOUND_LIES_BETWEEN_0_AND_UPPER_BOUND = r"$\param{d1} > 0$ and $\param{d1} + \param{d2} < 1$"
    UPPER_BOUND_DOES_NOT_ROUND_TO_1 = (
        r"$\param{d2} \ge 2^{-53}$, so that the upper bound does not round to 1, because $1 - 2^{-53}$ is the last "
        "float before 1"
    )


class LogitFunction(Formula):
    """`LogitFunction` is ``Q(x) - m + c`` on ``[d1, 1 - d2]``, with ``m = (Q(d1) + Q(1 - d2))/2``.

    ``Q(x) = log(x/(1 - x))``, the logit, is the inverse of the CDF of the logistic distribution, ``1/(1 + exp(-y))``.
    It increases from -infinity at 0 to infinity at 1, and is odd about 1/2, where it is 0.

    ``Q`` is close to a line in the middle, and goes to infinity at both ends as a logarithm does: next to 0, ``Q(x)``
    is about ``log(x)``, and next to 1, about ``-log(1 - x)``.

    - ``d1`` is the distance from 0 to the lower bound. It is above 0, because ``Q`` is -infinity at 0.
    - ``d2`` is the distance from the upper bound to 1. It is at least 2^-53, because ``1 - 2^-53`` is the largest
      float64 below 1; ``d1`` can be far smaller.

    ``d1 + d2`` is below 1, so that the interval is not empty.

    ``c`` adds to the function value, so the root lies where ``Q(x) = m - c``.

    References:
        - Berkson, J. (1944), "Application of the Logistic Function to Bio-Assay", Journal of the American Statistical
          Association 39(227), 357-365, for the name. https://doi.org/10.1080/01621459.1944.10500699
    """

    number = (2, 10, 4)
    name = "Logit function"
    stable_id = "scqd66pc"
    param_names = ("d1", "d2")
    param_conditions = (LogitFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d1: float, d2: float) -> float:
        """Evaluate ``Q(x) - (Q(d1) - Q(d2))/2 + c``.

        ``-Q(d2)`` equals ``Q(1 - d2)``, and keeps the digits of ``d2`` that the rounding of ``1 - d2`` drops.
        """
        return logit(x) - 0.5 * (logit(d1) - logit(d2)) + c

    def interval_bounds(self, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[d1, 1 - d2]``."""
        return (d1, 1.0 - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a lower bound extremely close to 0, different distances from the ends, and the middle.

        - A lower bound extremely close to 0: ``d1`` from 2^-100 to 2^-50, and ``d2`` from 2^-10 to 1/2. The range
          stops at 2^-100, because a lower bound even closer to 0 hardly makes the test problems harder.
        - Different distances from the ends: ``d1`` from 2^-50 to 1/4, and ``d2`` from 2^-50 to 1/2.
        - The middle: ``d1`` and ``d2`` from 0 to 0.5. `check_param_tuple_validity` drops the tuples with a bound at 0
          or 1, and the one whose bounds coincide at 0.5.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d1", -100.0, -50.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -10.0, -1.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=60,
                summary="The lower bound lies extremely close to 0, and the upper bound much less close to 1.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d1", -50.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -50.0, -1.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The bounds lie at different distances from 0 and 1, up to extremely close. The closer to either "
                    "end, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d1", 0.0, 0.5, 0.02),
                    ParamAxis("d2", 0.0, 0.5, 0.02),
                ),
                n_tuples=30,
                summary=(
                    "Both bounds stay clear of 0 and 1, so the function is close to a line. These test problems are "
                    "easy."
                ),
            ),
        )

    def check_param_tuple_validity(self, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogitFunctionParamConditions
        if not (d1 > 0.0 and d1 < 1.0 - d2):
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_LIES_BETWEEN_0_AND_UPPER_BOUND)
        elif not d2 >= 2.0**-53:
            return ParamTupleValidity.new_invalid(conditions.UPPER_BOUND_DOES_NOT_ROUND_TO_1)
        else:
            return ParamTupleValidity.new_valid()

    # Q(1/(1 + s)) is -log(s), so Q(1/4) is -log(3), and Q(2^-100) is -100*log(2) to within 2^-100
    test_cases = (
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.25}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.25}, x=0.75, c=0.0, expected=math.log(3.0)),
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.5}, x=0.25, c=0.0, expected=-0.5 * math.log(3.0)),
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.5}, x=0.5, c=0.5, expected=0.5 + 0.5 * math.log(3.0)),
        FormulaTestCase.value(params={"d1": 2.0**-100, "d2": 0.5}, x=0.5, c=0.0, expected=50.0 * math.log(2.0)),
        FormulaTestCase.value(params={"d1": 2.0**-100, "d2": 0.5}, x=1.0 / (1.0 + 2.0**50), c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"d1": 0.5, "d2": 2.0**-50}, x=1.0 - 2.0**-50, c=0.0, expected=0.5 * math.log(2.0**50 - 1.0)
        ),
        FormulaTestCase.invalid(params={"d1": 0.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"d1": 0.25, "d2": 0.0}),
        FormulaTestCase.invalid(params={"d1": 0.25, "d2": 2.0**-54}),  # 1 - d2 rounds to 1
        FormulaTestCase.invalid(params={"d1": 0.5, "d2": 0.5}),  # an empty interval
        FormulaTestCase.interval_bounds(params={"d1": 0.125, "d2": 0.25}, expected=(0.125, 0.75)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogitFunctionPresentation(FormulaPresentation, formula=LogitFunction):
    """This class declares what a reader sees of `LogitFunction`."""

    param_presentations = (
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from 0 to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the upper bound to 1."),
    )
    definitions = (
        (r"\fn{Q}(\x)", r"\ln\left(\frac{\x}{1 - \x}\right)"),
        (r"\tmp{m}", r"\frac{\fn{Q}(\param{d1}) + \fn{Q}(1 - \param{d2})}{2}"),
    )
    expression = r"\fn{Q}(\x) - \tmp{m} + \c"
    interval = r"[\param{d1}, 1 - \param{d2}]"
    summary = (
        "The logit, the inverse of the logistic function, with 1 root. It is close to a line in the middle, and goes "
        "to infinity at both ends as a logarithm does."
    )
    notes = (
        r"$\fn{Q}$ is the inverse of $\frac{1}{1 + e^{-\x}}$, the cumulative distribution function of the logistic "
        r"distribution, and $\fn{Q}(1 - \x) = -\fn{Q}(\x)$. In logistic regression, $\fn{Q}$ turns a probability into "
        "a number between minus infinity and infinity.",
        ROOT_WHERE_QUANTILE_IS_MEAN_OF_BOUND_VALUES_NOTE,
        r"The lower bound can lie far closer to 0 than the upper bound to 1, because $1 - 2^{-53}$ is the last float "
        r"before 1. The smallest $\param{d1}$ of the test problems is $2^{-100}$, because a lower bound even closer to "
        "0 hardly makes them harder.",
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
