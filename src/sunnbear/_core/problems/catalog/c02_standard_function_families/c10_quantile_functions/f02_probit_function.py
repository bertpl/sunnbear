"""This formula is the probit function, the normal quantile function, minus the mean of its values at the bounds."""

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
from sunnbear._core.utils.math_functions import normal_quantile

from .helpers import ROOT_WHERE_QUANTILE_IS_MEAN_OF_BOUND_VALUES_NOTE


class ProbitFunctionParamConditions(ParamConditionsEnum):
    """`ProbitFunctionParamConditions` holds the conditions on the parameters of `ProbitFunction`."""

    LOWER_BOUND_LIES_BETWEEN_0_AND_UPPER_BOUND = r"$\param{d1} > 0$ and $\param{d1} + \param{d2} < 1$"
    UPPER_BOUND_DOES_NOT_ROUND_TO_1 = r"$\param{d2} \ge 2^{-53}$, so that the upper bound does not round to 1"


class ProbitFunction(Formula):
    """`ProbitFunction` is ``Q(x) - m + c`` on ``[d1, 1 - d2]``, with ``m = (Q(d1) + Q(1 - d2))/2``.

    ``Q``, the probit function, is the inverse of the CDF of the standard normal distribution. It increases from
    -infinity at 0 to infinity at 1, and is odd about 1/2, where it is 0.

    ``Q`` is close to a line in the middle, and its absolute value grows only slowly toward both ends: next to 0,
    ``Q(x)`` is about ``-sqrt(-2*log(x))``.

    - ``d1`` is the distance from 0 to the lower bound. It is above 0, because ``Q`` is -infinity at 0.
    - ``d2`` is the distance from the upper bound to 1. It is at least 2^-53, because ``1 - 2^-53`` is the largest
      float64 below 1; ``d1`` can be far smaller.

    ``d1 + d2`` is below 1, so that the interval is not empty.

    ``c`` adds to the function value, so the root lies where ``Q(x) = m - c``.

    References:
        - Bliss, C. I. (1934), "The Method of Probits", Science 79(2037), 38-39, for the name.
          https://doi.org/10.1126/science.79.2037.38
    """

    number = (2, 10, 2)
    name = "Probit function"
    stable_id = "cx4j00m1"
    param_names = ("d1", "d2")
    param_conditions = (ProbitFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d1: float, d2: float) -> float:
        """Evaluate ``Q(x) - (Q(d1) - Q(d2))/2 + c``, which uses ``Q(1 - d2) = -Q(d2)``."""
        return normal_quantile(x) - 0.5 * (normal_quantile(d1) - normal_quantile(d2)) + c

    def interval_bounds(self, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[d1, 1 - d2]``."""
        return (d1, 1.0 - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the middle, both bounds extremely close to the ends, and a lower bound below 2^-53.

        - The middle: both bounds at a distance of 2^-28 to 1/4 from 0 and 1.
        - Both bounds extremely close to the ends: ``d1`` from 2^-53 to 2^-30, and ``d2`` from 2^-53 to 2^-29.
        - A lower bound below 2^-53: ``d1`` from 2^-1000 to 2^-60, and ``d2`` from 2^-53 to 1/4. The
          smallest ``d1`` is close to 2^-1022, the smallest normal float64.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d1", -28.0, -2.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -28.0, -2.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The interval holds the middle of the function. The closer the bounds are to 0 and 1, the more of "
                    "the function's steep ends the interval includes."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d1", -53.0, -30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -53.0, -29.0, 4.0, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "Both bounds lie extremely close to the ends, so the function is very steep at both sides of the "
                    "interval."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d1", -1000.0, -60.0, 10.0, ParamNotation.POW2),
                    ParamAxis("d2", -53.0, -2.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The lower bound lies far closer to 0 than the upper bound to 1, so the function is steepest at "
                    "the lower side."
                ),
            ),
        )

    def check_param_tuple_validity(self, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ProbitFunctionParamConditions
        if not (d1 > 0.0 and d1 < 1.0 - d2):
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_LIES_BETWEEN_0_AND_UPPER_BOUND)
        elif not d2 >= 2.0**-53:
            return ParamTupleValidity.new_invalid(conditions.UPPER_BOUND_DOES_NOT_ROUND_TO_1)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.25}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.25}, x=0.75, c=0.0, expected=0.6744897501960817),
        FormulaTestCase.value(params={"d1": 0.25, "d2": 0.25}, x=0.25, c=0.5, expected=0.5 - 0.6744897501960817),
        FormulaTestCase.value(params={"d1": 2.0**-1000, "d2": 0.25}, x=2.0**-1000, c=0.0, expected=-18.892750843680435),
        FormulaTestCase.value(params={"d1": 2.0**-1000, "d2": 0.25}, x=0.5, c=0.0, expected=18.218261093484355),
        FormulaTestCase.invalid(params={"d1": 0.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"d1": 0.25, "d2": 0.0}),
        FormulaTestCase.invalid(params={"d1": 0.25, "d2": 2.0**-54}),  # 1 - d2 rounds to 1
        FormulaTestCase.invalid(params={"d1": 0.5, "d2": 0.5}),  # an empty interval
        FormulaTestCase.interval_bounds(params={"d1": 0.125, "d2": 0.25}, expected=(0.125, 0.75)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ProbitFunctionPresentation(FormulaPresentation, formula=ProbitFunction):
    """This class declares what a reader sees of `ProbitFunction`."""

    param_presentations = (
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from 0 to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the upper bound to 1."),
    )
    definitions = ((r"\tmp{m}", r"\frac{\Phi^{-1}(\param{d1}) + \Phi^{-1}(1 - \param{d2})}{2}"),)
    expression = r"\Phi^{-1}(\x) - \tmp{m} + \c"
    interval = r"[\param{d1}, 1 - \param{d2}]"
    summary = (
        "The probit function, the inverse of the normal CDF, with 1 root. It is close to a line in the middle and "
        "steep toward its poles at 0 and 1."
    )
    notes = (
        r"$\Phi^{-1}$ is the inverse of $\normalcdf{\x}$, the cumulative distribution function of the standard normal "
        r"distribution, and $\Phi^{-1}(1 - \x) = -\Phi^{-1}(\x)$. Its absolute value grows only slowly toward 0 "
        r"and 1: next to 0, $\Phi^{-1}(\x)$ is about $-\sqrt{-2 \ln(\x)}$.",
        ROOT_WHERE_QUANTILE_IS_MEAN_OF_BOUND_VALUES_NOTE,
        r"The lower bound can lie far closer to 0 than the upper bound to 1, because $1 - 2^{-53}$ is the last float "
        r"before 1.",
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
