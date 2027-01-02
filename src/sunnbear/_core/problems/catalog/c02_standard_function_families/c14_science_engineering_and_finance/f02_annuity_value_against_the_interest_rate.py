"""This formula is the value of an annuity as a function of the interest rate, minus a level: ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import annuity_value


class AnnuityValueAgainstTheInterestRateParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `AnnuityValueAgainstTheInterestRate`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    ROOT_IS_INSIDE_INTERVAL = r"$0 < \param{r} < \param{b}$, so that the root lies inside the interval"


class AnnuityValueAgainstTheInterestRate(Formula):
    """`AnnuityValueAgainstTheInterestRate` is ``F(x - c) - F(r)`` on ``[0, b]``.

    ``F(x) = (1 - (1 + x)^(-n))/x`` is the present value of ``n`` payments of 1 each, paid at the end of each period, at
    the interest rate ``x`` per period. For a loan, ``F(r)`` is the borrowed amount divided by the payment per period,
    so the root is the loan's interest rate.

    ``F`` always decreases. It is ``n`` at a rate of 0, drops steeply from there for a large ``n``, and decays slowly as
    ``1/x`` at a high rate.

    - ``n`` is the number of payments, an integer of at least 1.
    - ``r`` is the root at ``c = 0``, the interest rate per period.
    - ``b`` is the upper bound of the interval, above ``r``.

    ``c`` shifts x, so the root lies at ``x = r + c``. A shift can make the rate negative next to the lower bound; ``F``
    is defined above its pole at a rate of -1, and grows toward the pole.

    The formula subtracts ``F(r)`` from ``F(x - c)`` directly, so rounding makes it exactly 0 on a band around the root.
    The band is far narrower than the accuracy to which a solver finds the root.
    """

    number = (2, 14, 2)
    name = "Annuity value against the interest rate"
    stable_id = "ytaa577d"
    param_names = ("n", "r", "b")
    param_conditions = (AnnuityValueAgainstTheInterestRateParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, b: float) -> float:
        """Evaluate ``F(x - c) - F(r)``."""
        return annuity_value(x - c, n) - annuity_value(r, n)

    def interval_bounds(self, n: float, r: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of ``n`` from 2 to 1024, ``r`` from 10^-4 to 1 and ``b`` from 1 to 2^30.

        `check_param_tuple_validity` drops the tuples with ``r >= b``. The widest intervals reach far beyond the
        interest rate of any loan, because they give the hardest test problems.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 10.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("r", -4.0, 0.0, 0.25, ParamNotation.POW10),
                    ParamAxis("b", 0.0, 30.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=400,
                summary=(
                    "The root is the interest rate of a loan, from a tiny rate to a very high one. More payments and a "
                    "wider interval make the test problems harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, r: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = AnnuityValueAgainstTheInterestRateParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)
        elif not 0.0 < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0, "r": 1.0, "b": 4.0}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"n": 2.0, "r": 1.0, "b": 4.0}, x=1.5, c=0.5, expected=0.0),
        FormulaTestCase.value(params={"n": 2.0, "r": 1.0, "b": 4.0}, x=0.0, c=0.0, expected=1.25),  # 2 - 3/4
        FormulaTestCase.value(params={"n": 2.0, "r": 1.0, "b": 4.0}, x=3.0, c=0.0, expected=-0.4375),  # 5/16 - 3/4
        FormulaTestCase.value(params={"n": 1.0, "r": 3.0, "b": 9.0}, x=8.0, c=0.0, expected=-5.0 / 36.0),  # 1/9 - 1/4
        FormulaTestCase.invalid(params={"n": 0.0, "r": 1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.5, "r": 1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "r": 0.0, "b": 4.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"n": 2.0, "r": 4.0, "b": 4.0}),
        FormulaTestCase.interval_bounds(params={"n": 2.0, "r": 1.0, "b": 4.0}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AnnuityValueAgainstTheInterestRatePresentation(FormulaPresentation, formula=AnnuityValueAgainstTheInterestRate):
    """This class declares what a reader sees of `AnnuityValueAgainstTheInterestRate`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of payments."),
        ParamPresentation("r", latex_symbol="r", meaning=r"The interest rate per period that is the root at $\c = 0$."),
        ParamPresentation("b", latex_symbol="b", meaning="The highest interest rate of the interval."),
    )
    definitions = ((r"\fn{F}(\x)", r"\frac{1 - (1 + \x)^{-\param{n}}}{\x}"),)
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = r"[0, \param{b}]"
    summary = (
        "The value of a series of equal payments as a function of the interest rate, minus a level, with 1 root: the "
        "interest rate of a loan. The function drops steeply next to an interest rate of 0 and then decays slowly."
    )
    notes = (
        r"$\fn{F}(\x)$ is the present value of $\param{n}$ payments of 1 each, paid at the end of each period, at the "
        r"interest rate $\x$ per period. For a loan, $\fn{F}(\param{r})$ is the borrowed amount divided by the payment "
        "per period.",
        r"At an interest rate of 0, $\fn{F}$ takes its limit $\param{n}$. Next to a rate of 0, "
        r"$1 - (1 + \x)^{-\param{n}}$ is computed without cancellation.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
