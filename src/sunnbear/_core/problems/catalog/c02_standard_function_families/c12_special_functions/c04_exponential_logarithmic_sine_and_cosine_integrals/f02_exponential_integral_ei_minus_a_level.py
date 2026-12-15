"""This formula is the exponential integral Ei minus a level, ``Ei(x*exp(-c)) - Ei(r)``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX
from sunnbear._core.utils.double_double import dd_sub_float, two_product
from sunnbear._core.utils.math_functions import exponential_integral_ei_difference

# Above 700 and below -700, the interval would hold values of Ei close to overflowing or underflowing float64.
_LARGEST_MAGNITUDE_OF_A_BOUND = 700.0


class ExponentialIntegralEiMinusALevel(Formula):
    """`ExponentialIntegralEiMinusALevel` is ``Ei(x*exp(-c)) - Ei(r)`` on ``[r - d1, r + d2]``.

    ``Ei`` has a logarithmic singularity at 0, where it is about ``gamma + ln|x|``:

    - on ``x > 0``, it rises from minus infinity through its only zero at 0.3725, and grows as ``exp(x)/x`` for a large
      ``x``;
    - on ``x < 0``, it approaches 0 from below as ``-exp(x)/|x|`` for x toward minus infinity, and falls to minus
      infinity at the singularity.

    - ``r`` is the root at ``c = 0``, where ``Ei`` crosses the level ``Ei(r)``.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    A tuple is valid only when the interval lies on 1 side of the singularity, where ``Ei`` is monotonic, and inside
    ``[-700, 700]``.

    ``c`` scales x about the singularity, so the root lies at ``x = r*exp(c)``, and the singularity stays outside the
    interval. A shift of x would move the singularity into the interval: ``Ei`` goes to minus infinity on both sides of
    0, so the function would keep its sign at the bound next to the singularity.

    The formula computes ``Ei(r + u) - Ei(r)`` with `exponential_integral_ei_difference`, where
    ``u = x*exp(-c) - r``. Next to the root, `exponential_integral_ei_difference` integrates the derivative
    ``exp(t)/t`` from ``r`` to ``r + u`` as a power series in ``u``, so that the difference does not cancel, also where
    ``Ei(r)`` is close to its limit 0 toward minus infinity.

    References:
        - NIST Digital Library of Mathematical Functions, §6.2, for the definition. https://dlmf.nist.gov/6.2
    """

    number = (2, 12, 4, 2)
    name = "Exponential integral Ei minus a level"
    param_names = ("r", "d1", "d2")

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``Ei(r + u) - Ei(r)`` with `exponential_integral_ei_difference`, at ``u = x*exp(-c) - r``.

        The product ``x*exp(-c)`` is a double-double, which holds it without rounding: the product rounded to float64
        equals ``r`` on several floats of ``x`` around the root, so ``u`` would be 0 on all of them.
        """
        u = dd_sub_float(two_product(x, math.exp(-c)), r).hi
        return exponential_integral_ei_difference(u, r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: crossings next to the singularity on both sides, where Ei grows, and on the tail.

        - Next to the singularity: ``r = 0.1`` and ``r = -0.1``, where ``Ei`` is close to ``gamma + ln|x|``, with the
          bound toward the singularity from 0.09 down to 0.01 from it.
        - Where Ei grows: ``r`` at 1, 4, 16 and 64, where ``Ei`` grows about as ``exp(x)/x``; the empirical
          difficulty index (EDI) rises with ``d2``.
        - On the tail: ``r`` at -1, -8 and -64, where ``Ei`` approaches 0 about as ``-exp(x)/|x|``; the EDI rises
          with ``d1``.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.1, 0.1, 1.0),
                    ParamAxis("d1", 0.01, 0.09, 0.04),
                    ParamAxis("d2", -3.0, 3.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    r"Right of the singularity: $\param{r} = 0.1$, $\param{d1}$ from 0.01 to 0.09, and $\param{d2}$ "
                    r"from $2^{-3}$ to $2^3$."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -0.1, -0.1, 1.0),
                    ParamAxis("d1", -3.0, 3.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", 0.01, 0.09, 0.04),
                ),
                summary=(
                    r"Left of the singularity: $\param{r} = -0.1$, $\param{d1}$ from $2^{-3}$ to $2^3$, and "
                    r"$\param{d2}$ from 0.01 to 0.09."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.0, 6.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d1", -2.0, 2.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 6.0, 2.0, ParamNotation.POW2),
                ),
                summary=(
                    r"Where $\operatorname{Ei}$ grows: $\param{r}$ from 1 to $2^6$, $\param{d1}$ from $2^{-2}$ to "
                    r"$2^2$, and $\param{d2}$ from $2^{-2}$ to $2^6$."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.0, 6.0, 3.0, ParamNotation.NEG_POW2),
                    ParamAxis("d1", -2.0, 6.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 2.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    r"On the tail: $\param{r}$ from $-1$ to $-2^6$, $\param{d1}$ from $2^{-2}$ to $2^6$, and "
                    r"$\param{d2}$ from $2^{-2}$ to $2^2$."
                ),
            ),
        )

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        lower, upper = self.interval_bounds(r, d1, d2)
        if not (d1 > 0.0 and d2 > 0.0 and lower >= -_LARGEST_MAGNITUDE_OF_A_BOUND):
            return False
        elif r > 0.0:
            return lower > 0.0 and upper <= _LARGEST_MAGNITUDE_OF_A_BOUND
        else:
            return upper < 0.0

    test_cases = (
        FormulaTestCase.value(params={"r": 2.0, "d1": 1.0, "d2": 1.0}, x=2.0, c=0.0, expected=0.0),
        # c scales x: the value at 1*exp(0.5) and c = 0.5 is Ei(1) - Ei(2)
        FormulaTestCase.value(
            params={"r": 2.0, "d1": 1.0, "d2": 1.0}, x=math.exp(0.5), c=0.5, expected=-3.059116539645953, rtol=1e-14
        ),
        # Ei(1) - Ei(2) = 1.8951178163559368 - 4.954234356001890
        FormulaTestCase.value(
            params={"r": 2.0, "d1": 1.0, "d2": 1.0}, x=1.0, c=0.0, expected=-3.059116539645953, rtol=1e-14
        ),
        # Ei(-2) - Ei(-1) = -0.04890051070806112 + 0.21938393439552029
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 1.0, "d2": 0.5}, x=-2.0, c=0.0, expected=0.17048342368745917, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"r": 2.0, "d1": 1.0, "d2": 0.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"r": 0.5, "d1": 0.5, "d2": 1.0}),  # the singularity on the lower bound
        FormulaTestCase.invalid(params={"r": -0.5, "d1": 1.0, "d2": 0.75}),  # the singularity inside the interval
        FormulaTestCase.invalid(params={"r": 690.0, "d1": 1.0, "d2": 16.0}),  # the upper bound above 700
        FormulaTestCase.invalid(params={"r": -690.0, "d1": 16.0, "d2": 1.0}),  # the lower bound below -700
        FormulaTestCase.interval_bounds(params={"r": 8.0, "d1": 0.25, "d2": 2.0}, expected=(7.75, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ExponentialIntegralEiMinusALevelPresentation(FormulaPresentation, formula=ExponentialIntegralEiMinusALevel):
    """This class declares what a reader sees of `ExponentialIntegralEiMinusALevel`."""

    param_presentations = (
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = ((r"\tmp{u}", r"\x e^{-\c} - \param{r}"),)
    expression = r"\operatorname{Ei}(\param{r} + \tmp{u}) - \operatorname{Ei}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The exponential integral Ei minus a level, with 1 root, where Ei crosses the level: next to its logarithmic "
        "singularity at 0 on either side, where Ei grows exponentially, or on the near-flat approach to the limit 0 "
        "toward minus infinity."
    )
    notes = (
        r"$\operatorname{Ei}(\x)$ is the exponential integral: the negative of the principal value of the integral "
        r"of $\frac{e^{-t}}{t}$ from $-\x$ to $\infty$.",
        r"$\tmp{u}$ is computed from the exact product of $\x$ and $e^{-\c}$, so that it is not 0 on several floats of "
        r"$\x$ around the root.",
        r"Next to the root, the formula integrates the derivative $\frac{e^t}{t}$ from $\param{r}$ to "
        r"$\param{r} + \tmp{u}$ as a power series in $\tmp{u}$, so that the formula keeps full precision there, also "
        r"where both values of $\operatorname{Ei}$ lie close to the limit 0.",
        r"$\c$ scales $\x$ about the singularity at 0, so the singularity stays outside the interval. A shift of $\x$ "
        r"would move it inside: $\operatorname{Ei}$ goes to $-\infty$ on both sides of 0, so the function would keep "
        "its sign at the bound next to the singularity.",
    )
    param_conditions = (
        r"$\param{d1} > 0$ and $\param{d2} > 0$",
        r"the interval lies on 1 side of the singularity at 0, and inside $[-700, 700]$",
    )
    effect_of_c = ScalesX()
