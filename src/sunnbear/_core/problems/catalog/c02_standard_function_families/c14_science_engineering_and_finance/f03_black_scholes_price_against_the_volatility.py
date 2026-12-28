"""This formula is the Black-Scholes price as a function of the volatility, minus a level: ``P(x - c) - P(r)``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES, black_scholes_price

# Next to the lower bound, f is about ``-P(r)``, and Ridders' method, one of the solvers, squares f. So ``P(r)`` must be
# above the square root of ``10^-HIGHEST_N_DECADES_OF_FUNCTION_VALUES``, which keeps that square from underflowing.
_LOWEST_PRICE_AT_ROOT = 10.0 ** (-0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)


class BlackScholesPriceAgainstTheVolatilityParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `BlackScholesPriceAgainstTheVolatility`."""

    K_IS_POSITIVE = r"$\param{k} > 0$"
    ROOT_IS_INSIDE_INTERVAL = r"$0 < \param{r} < \param{b}$, so that the root lies inside the interval"
    PRICE_AT_ROOT_IS_LARGE_ENOUGH = r"$\fn{P}(\param{r}) > 10^{-150}$"
    PRICE_AT_ROOT_IS_BELOW_PRICE_AT_UPPER_BOUND = (
        r"$\fn{P}(\param{r}) < \fn{P}(\param{b})$ in float64, where $\fn{P}$ rounds to 1 at a high volatility"
    )


class BlackScholesPriceAgainstTheVolatility(Formula):
    """`BlackScholesPriceAgainstTheVolatility` is ``P(x - c) - P(r)`` on ``[0, b]``.

    ``P(s) = Phi(-k/s + s/2) - exp(k)*Phi(-k/s - s/2)`` is the price of a call option at the volatility ``s``, divided
    by the discounted forward price, with ``Phi`` the CDF of the standard normal distribution. The root is the
    volatility at which the option has the price ``P(r)``, its implied volatility.

    ``P`` always increases. Next to ``s = 0`` it is extremely flat, because it approaches 0 as fast as
    ``exp(-k^2/(2*s^2))``. For a larger ``s``, it rises and levels off to 1. For ``s <= 0``, which a shift by ``c`` can
    give, ``P`` is 0.

    - ``k`` is the logarithm of the ratio of the strike price to the forward price, above 0, so the strike price lies
      above the forward price. At ``k = 0``, ``P(s)`` is ``2*Phi(s/2) - 1``, a normal CDF, which the category of
      cumulative distributions holds.
    - ``r`` is the root at ``c = 0``.
    - ``b`` is the upper bound of the interval, above ``r``.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula subtracts ``P(r)`` from ``P(x - c)`` directly, so rounding makes it exactly 0 on a band around the root.
    The band is far narrower than the accuracy to which a solver finds the root.

    References:
        - Black, F. & Scholes, M. (1973). The Pricing of Options and Corporate Liabilities. Journal of Political
          Economy, 81(3), 637-654. https://doi.org/10.1086/260062
        - Black, F. (1976). The pricing of commodity contracts. Journal of Financial Economics, 3(1-2), 167-179, for the
          price in terms of the forward price. https://doi.org/10.1016/0304-405X(76)90024-6
    """

    number = (2, 14, 3)
    name = "Black-Scholes price against the volatility"
    stable_id = "w4y4lido"
    param_names = ("k", "r", "b")
    param_conditions = (BlackScholesPriceAgainstTheVolatilityParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, r: float, b: float) -> float:
        """Evaluate ``P(x - c) - P(r)``."""
        return black_scholes_price(x - c, k) - black_scholes_price(r, k)

    def interval_bounds(self, k: float, r: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of ``k`` from 1/64 to 2, ``r`` from 1/32 to 4 and ``b`` from 1 to 2^30.

        `check_param_tuple_validity` drops the tuples with ``r >= b``, and those with a price at the root so low that
        its square would underflow.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("k", -6.0, 1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("r", -5.0, 2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 30.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=400,
                summary=(
                    "The root is an option's implied volatility. Next to a volatility of 0, the price is nearly flat, "
                    "and at a high volatility it levels off. Test problems get harder as the interval gets wider."
                ),
            ),
        )

    def check_param_tuple_validity(self, k: float, r: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = BlackScholesPriceAgainstTheVolatilityParamConditions
        if not k > 0.0:
            return ParamTupleValidity.new_invalid(conditions.K_IS_POSITIVE)
        elif not 0.0 < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)

        price_at_root = black_scholes_price(r, k)
        if not price_at_root > _LOWEST_PRICE_AT_ROOT:
            return ParamTupleValidity.new_invalid(conditions.PRICE_AT_ROOT_IS_LARGE_ENOUGH)
        elif not price_at_root < black_scholes_price(b, k):
            return ParamTupleValidity.new_invalid(conditions.PRICE_AT_ROOT_IS_BELOW_PRICE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"k": 0.5, "r": 1.0, "b": 8.0}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"k": 0.5, "r": 1.0, "b": 8.0}, x=1.25, c=0.25, expected=0.0),
        # P(2) - P(1), from mpmath at 40 digits
        FormulaTestCase.value(params={"k": 0.5, "r": 1.0, "b": 8.0}, x=2.0, c=0.0, expected=0.36076391039905663),
        # below a volatility of 0, -P(1) = -(Phi(0) - exp(1/2)*Phi(-1))
        FormulaTestCase.value(
            params={"k": 0.5, "r": 1.0, "b": 8.0},
            x=0.0,
            c=0.25,
            expected=0.5 * math.exp(0.5) * math.erfc(math.sqrt(0.5)) - 0.5,
        ),
        # P(1) - P(1/8), from mpmath at 40 digits
        FormulaTestCase.value(params={"k": 2.0, "r": 0.125, "b": 8.0}, x=1.0, c=0.0, expected=0.020923635821113731),
        FormulaTestCase.invalid(params={"k": 0.0, "r": 1.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"k": 0.5, "r": 0.0, "b": 8.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"k": 0.5, "r": 8.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"k": 2.0, "r": 0.0625, "b": 8.0}),  # the price at the root is about 1e-227
        FormulaTestCase.invalid(params={"k": 0.5, "r": 50.0, "b": 60.0}),  # the price rounds to 1 at r and at b
        FormulaTestCase.interval_bounds(params={"k": 0.5, "r": 1.0, "b": 8.0}, expected=(0.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BlackScholesPriceAgainstTheVolatilityPresentation(
    FormulaPresentation, formula=BlackScholesPriceAgainstTheVolatility
):
    """This class declares what a reader sees of `BlackScholesPriceAgainstTheVolatility`."""

    param_presentations = (
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning=(
                "The logarithm of the ratio of the strike price to the forward price. The higher it is, the further "
                "the price has to rise before exercising the option pays off."
            ),
        ),
        ParamPresentation("r", latex_symbol="r", meaning=r"The implied volatility, the root at $\c = 0$."),
        ParamPresentation("b", latex_symbol="b", meaning="The highest volatility of the interval."),
    )
    definitions = (
        (
            r"\fn{P}(\x)",
            r"\begin{cases} "
            r"\normalcdf{-\frac{\param{k}}{\x} + \frac{\x}{2}} "
            r"- e^{\param{k}} \normalcdf{-\frac{\param{k}}{\x} - \frac{\x}{2}} & \text{if } \x > 0 \\ "
            r"0 & \text{otherwise} "
            r"\end{cases}",
        ),
    )
    expression = r"\fn{P}(\x - \c) - \fn{P}(\param{r})"
    interval = r"[0, \param{b}]"
    summary = (
        "The Black-Scholes price of an option as a function of the volatility, minus a level, with 1 root: the "
        "option's implied volatility. At a low volatility, the function is extremely flat."
    )
    notes = (
        r"$\fn{P}(\x)$ is the price of a call option, divided by the discounted forward price, which leaves "
        r"$\param{k}$ as the only other quantity. The volatility $\x$ covers the option's whole life: it is the "
        r"volatility per year times the square root of the number of years.",
        r"At a low volatility, the 2 terms of $\fn{P}$ nearly cancel. The formula then computes $\fn{P}$ from the "
        r"ratio of the normal distribution's upper tail to its density, which keeps nearly full precision.",
        r"$\param{k} = 0$ is left out, because $\fn{P}(\x)$ is then $2 \normalcdf{\frac{\x}{2}} - 1$, a normal CDF.",
        r"Next to the lower bound, the function is close to $-\fn{P}(\param{r})$. Ridders' method squares function "
        r"values, so $\fn{P}(\param{r})$ has a lower limit that keeps the square from underflowing to 0.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
