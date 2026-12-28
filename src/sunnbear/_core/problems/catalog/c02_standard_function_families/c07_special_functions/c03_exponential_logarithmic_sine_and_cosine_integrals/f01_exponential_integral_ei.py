"""This formula is the exponential integral Ei, with or without a level, ``Ei(x*exp(-c)) - w*Ei(r)``."""

import math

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX
from sunnbear._core.utils.double_double import dd_sub_float, two_product
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    exponential_integral_ei,
    exponential_integral_ei_difference,
)

# Below -700, the interval would hold values of Ei close to underflowing float64.
_LOWEST_LOWER_BOUND = -700.0


class ExponentialIntegralEiParamConditions(ParamConditionsEnum):
    """`ExponentialIntegralEiParamConditions` holds the conditions on the parameters of `ExponentialIntegralEi`."""

    W_IS_0_OR_1 = r"$\param{w}$ is 0 or 1"
    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$"
    INTERVAL_LIES_ON_1_SIDE_OF_SINGULARITY_AND_NOT_TOO_FAR_LEFT = (
        r"the interval lies on 1 side of the singularity at 0, and starts at $-700$ or higher, because further left, "
        r"the values of $\operatorname{Ei}$ come close to underflowing to 0"
    )
    AT_W_0_INTERVAL_HOLDS_ZERO_OF_EI = r"at $\param{w} = 0$, the zero of $\operatorname{Ei}$ lies inside the interval"
    VALUE_AT_UPPER_BOUND_IS_SQUARABLE = (
        r"$f \le 10^{150}$ at the upper bound, for $\c = 0$, because some solvers square the function's values"
    )


class ExponentialIntegralEi(Formula):
    """`ExponentialIntegralEi` is ``Ei(x*exp(-c)) - w*Ei(r)`` on ``[r - d1, r + d2]``, for ``w`` 0 or 1.

    ``Ei`` has a logarithmic singularity at 0, where it is about ``gamma + ln|x|``:

    - on ``x > 0``, it rises from minus infinity through its only zero at 0.3725, and grows as ``exp(x)/x`` for a large
      ``x``;
    - on ``x < 0``, it approaches 0 from below as ``-exp(x)/|x|`` for x toward minus infinity, and falls to minus
      infinity at the singularity.

    - ``w`` is the weight of the level ``Ei(r)``:

      - at ``w = 1``, ``Ei`` crosses the level ``Ei(r)``, and the root at ``c = 0`` is ``r``;
      - at ``w = 0``, there is no level, and the root at ``c = 0`` is the zero of ``Ei``. ``r`` then only places the
        interval.
    - ``d1`` and ``d2`` are the distances from ``r`` to the lower and the upper bound.

    A tuple is valid only when the interval lies on 1 side of the singularity, where ``Ei`` is monotonic, and starts at
    `_LOWEST_LOWER_BOUND` or higher. At the upper bound, the function must be at most `HIGHEST_ABS_FUNCTION_VALUE`,
    which it passes near ``x = 350``.

    At ``w = 0``, the interval must hold the zero of ``Ei``. Another value of ``w`` is not valid: it would put the root
    where no parameter gives it.

    ``c`` scales x about the singularity, so ``c`` multiplies the root by ``exp(c)``, and the singularity stays outside
    the interval. A shift of x would move the singularity into the interval: ``Ei`` goes to minus infinity on both
    sides of 0, so the function would keep its sign at the bound next to the singularity.

    At ``w = 0``, the formula computes ``Ei(x*exp(-c))``, as `exponential_integral_ei` keeps its relative accuracy next
    to the zero. At ``w = 1``, it computes ``Ei(r + offset) - Ei(r)`` with `exponential_integral_ei_difference`, where
    ``offset = x*exp(-c) - r``. Next to the root, `exponential_integral_ei_difference` integrates the derivative
    ``exp(t)/t`` from ``r`` to ``r + offset`` as a power series in ``offset``, so that the difference does not cancel,
    also where ``Ei(r)`` is close to its limit 0 toward minus infinity.

    References:
        - NIST Digital Library of Mathematical Functions, §6.2 for the definition, and §6.13 for the zero.
          https://dlmf.nist.gov/6.2
    """

    number = (2, 7, 3, 1)
    name = "Exponential integral Ei"
    stable_id = "vyq2vot1"
    param_names = ("w", "r", "d1", "d2")
    param_conditions = (ExponentialIntegralEiParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, w: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``Ei(x*exp(-c)) - w*Ei(r)``, at ``w = 1`` from ``offset = x*exp(-c) - r`` without cancellation.

        At ``w = 1``, the product ``x*exp(-c)`` is a double-double, which holds it without rounding: the product rounded
        to float64 equals ``r`` on several floats of ``x`` around the root, so ``offset`` would be 0 on all of them.
        """
        scale = math.exp(-c)
        if w == 0.0:
            return exponential_integral_ei(x * scale)
        else:
            offset = dd_sub_float(two_product(x, scale), r).hi
            return exponential_integral_ei_difference(offset, r)

    def interval_bounds(self, w: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: the zero, crossings next to the singularity on both sides, where Ei grows, and on the tail.

        - The zero: ``w = 0``, and ``r = 0.4``, a round value close to the zero at 0.3725, so that ``d1`` and ``d2`` are
          close to the distances from the root to the bounds.

          The lower bound runs from 0.35 down to the singularity, and the upper bound up to 256.4; the empirical
          difficulty index (EDI) rises with ``d2``. The other recipes have ``w = 1``.
        - Right of the singularity: ``r = 0.1``, where ``Ei`` is close to ``gamma + ln|x|``, with the lower bound from
          0.09 down to the singularity, and the upper bound up to 256.1.
        - Left of the singularity: ``r`` from -1/8 to -2^-15, where ``Ei`` is also close to ``gamma + ln|x|``, with
          ``d1`` from 1/8 to 8 and ``d2`` from 2^-20 to 1/16.
        - Where Ei grows: ``r`` at 1, 4, 16 and 64, where ``Ei`` grows about as ``exp(x)/x``, with ``d2`` up to 2^8;
          the EDI rises with ``d2``.
        - On the tail: ``r`` from -1/8 to -2^8, where ``Ei`` approaches 0 about as ``-exp(x)/|x|``; the EDI rises with
          ``d1``.

        `check_param_tuple_validity` drops the tuples whose interval would reach the singularity.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("w", 0.0, 0.0, 1.0),
                    ParamAxis("r", 0.4, 0.4, 1.0),
                    ParamAxis("d1", 0.05, 0.4, 0.025),
                    ParamAxis("d2", -2.0, 8.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=26,
                summary=(
                    r"The root is that of $\operatorname{Ei}$ itself. Test problems get harder as the interval reaches "
                    "further into the exponential growth on its right."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("w", 1.0, 1.0, 1.0),
                    ParamAxis("r", 0.1, 0.1, 1.0),
                    ParamAxis("d1", 0.01, 0.1, 0.005),
                    ParamAxis("d2", -3.0, 8.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=24,
                summary=(
                    "The root lies just right of the singularity at 0, with the lower bound even closer. From the root "
                    "toward that bound, the function falls ever more steeply. Test problems get harder as the interval "
                    "reaches further into the exponential growth on its right."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("w", 1.0, 1.0, 1.0),
                    ParamAxis("r", -15.0, -3.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("d1", -3.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -20.0, -4.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=70,
                summary=(
                    "The root lies just left of the singularity at 0, up to extremely close to it, with the upper "
                    "bound even closer. From the root toward that bound, the function falls ever more steeply."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("w", 1.0, 1.0, 1.0),
                    ParamAxis("r", 0.0, 6.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d1", -2.0, 2.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 8.0, 2.0, ParamNotation.POW2),
                ),
                summary=(
                    r"The root lies further right of the singularity, up to where $\operatorname{Ei}$ grows almost "
                    "exponentially. Test problems get harder as the interval extends further beyond the root."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("w", 1.0, 1.0, 1.0),
                    ParamAxis("r", -3.0, 8.0, 1.0, ParamNotation.NEG_POW2),
                    ParamAxis("d1", -2.0, 6.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -4.0, 2.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=100,
                summary=(
                    r"The root lies further left of the singularity, where $\operatorname{Ei}$ levels off toward its "
                    r"limit 0, up to where $\operatorname{Ei}$ is extremely small. Test problems get harder as the "
                    "interval reaches further left."
                ),
            ),
        )

    def check_param_tuple_validity(self, w: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ExponentialIntegralEiParamConditions
        if w not in (0.0, 1.0):
            return ParamTupleValidity.new_invalid(conditions.W_IS_0_OR_1)
        elif not (d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE)

        lower, upper = self.interval_bounds(w, r, d1, d2)
        if r < 0.0:
            is_on_1_side_of_singularity = upper < 0.0
        else:
            is_on_1_side_of_singularity = lower > 0.0
        if not (is_on_1_side_of_singularity and lower >= _LOWEST_LOWER_BOUND):
            return ParamTupleValidity.new_invalid(
                conditions.INTERVAL_LIES_ON_1_SIDE_OF_SINGULARITY_AND_NOT_TOO_FAR_LEFT
            )
        elif w == 0.0 and not (r >= 0.0 and exponential_integral_ei(lower) < 0.0 < exponential_integral_ei(upper)):
            return ParamTupleValidity.new_invalid(conditions.AT_W_0_INTERVAL_HOLDS_ZERO_OF_EI)
        elif not self.parametrized_fun(upper, 0.0, w, r, d1, d2) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.VALUE_AT_UPPER_BOUND_IS_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"w": 1.0, "r": 2.0, "d1": 1.0, "d2": 1.0}, x=2.0, c=0.0, expected=0.0),
        # c scales x: the value at 1*exp(0.5) and c = 0.5 is Ei(1) - Ei(2)
        FormulaTestCase.value(
            params={"w": 1.0, "r": 2.0, "d1": 1.0, "d2": 1.0},
            x=math.exp(0.5),
            c=0.5,
            expected=-3.059116539645953,
            rtol=1e-14,
        ),
        # Ei(1) - Ei(2) = 1.8951178163559368 - 4.954234356001890
        FormulaTestCase.value(
            params={"w": 1.0, "r": 2.0, "d1": 1.0, "d2": 1.0}, x=1.0, c=0.0, expected=-3.059116539645953, rtol=1e-14
        ),
        # Ei(-2) - Ei(-1) = -0.04890051070806112 + 0.21938393439552029
        FormulaTestCase.value(
            params={"w": 1.0, "r": -1.0, "d1": 1.0, "d2": 0.5}, x=-2.0, c=0.0, expected=0.17048342368745917, rtol=1e-14
        ),
        # w = 0: no level, and the interval must hold the zero at 0.3725
        FormulaTestCase.value(
            params={"w": 0.0, "r": 0.4, "d1": 0.2, "d2": 2.0}, x=1.0, c=0.0, expected=1.8951178163559368, rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"w": 0.0, "r": 0.4, "d1": 0.2, "d2": 2.0},
            x=2.0 * math.exp(0.5),
            c=0.5,
            expected=4.954234356001890,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"w": 0.0, "r": 0.4, "d1": 0.02, "d2": 2.0}),  # the zero below the interval
        FormulaTestCase.invalid(params={"w": 0.0, "r": 0.2, "d1": 0.1, "d2": 0.1}),  # the zero above the interval
        FormulaTestCase.invalid(params={"w": 0.0, "r": -1.0, "d1": 0.5, "d2": 0.5}),  # Ei has no zero below 0
        FormulaTestCase.invalid(params={"w": 0.5, "r": 2.0, "d1": 1.0, "d2": 1.0}),  # a weight other than 0 and 1
        FormulaTestCase.invalid(params={"w": 1.0, "r": 2.0, "d1": 1.0, "d2": 0.0}),  # the root on the upper bound
        FormulaTestCase.invalid(
            params={"w": 1.0, "r": 0.5, "d1": 0.5, "d2": 1.0}
        ),  # the singularity on the lower bound
        FormulaTestCase.invalid(
            params={"w": 1.0, "r": -0.5, "d1": 1.0, "d2": 0.75}
        ),  # the singularity inside the interval
        FormulaTestCase.invalid(params={"w": 1.0, "r": -690.0, "d1": 16.0, "d2": 1.0}),  # the lower bound below -700
        FormulaTestCase.invalid(params={"w": 1.0, "r": 64.0, "d1": 1.0, "d2": 300.0}),  # f is too large at 364
        FormulaTestCase.interval_bounds(params={"w": 1.0, "r": 8.0, "d1": 0.25, "d2": 2.0}, expected=(7.75, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ExponentialIntegralEiPresentation(FormulaPresentation, formula=ExponentialIntegralEi):
    """This class declares what a reader sees of `ExponentialIntegralEi`."""

    param_presentations = (
        ParamPresentation(
            "w",
            latex_symbol="w",
            meaning=r"The weight of the level $\operatorname{Ei}(\param{r})$: 1 for a crossing of that level, 0 for "
            r"the zero of $\operatorname{Ei}$.",
        ),
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=r"The point from which $\param{d1}$ and $\param{d2}$ measure the interval; at $\param{w} = 1$, "
            r"also the root at $\c = 0$.",
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning=r"The distance from $\param{r}$ to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning=r"The distance from $\param{r}$ to the upper bound."),
    )
    expression = r"\operatorname{Ei}(\x e^{-\c}) - \param{w} \cdot \operatorname{Ei}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The exponential integral Ei, with 1 root: the zero of Ei, next to its logarithmic singularity at 0, or a "
        "crossing of a level, next to that singularity on either side, where Ei grows exponentially, or on the "
        "near-flat approach to the limit 0 toward minus infinity."
    )
    notes = (
        r"$\operatorname{Ei}(\x)$ is the exponential integral: the negative of the principal value of the integral of "
        r"$\frac{e^{-t}}{t}$ from $-\x$ to $\infty$.",
        r"At $\param{w} = 0$ there is no level, so the root at $\c = 0$ is the zero of $\operatorname{Ei}$, at about "
        r"0.3725, and $\param{r}$ only places the interval.",
        r"At $\param{w} = 1$, $\Delta = \x e^{-\c} - \param{r}$, the offset from the root, is computed from the exact "
        r"product of $\x$ and $e^{-\c}$, so that it is not 0 on several floats of $\x$ around the root.",
        r"At $\param{w} = 1$, next to the root, the formula integrates the derivative $\frac{e^t}{t}$ from $\param{r}$ "
        r"to $\param{r} + \Delta$ as a power series in $\Delta$, so that the formula keeps full precision there, also "
        r"where both values of $\operatorname{Ei}$ lie close to the limit 0.",
        r"$\c$ scales $\x$ about the singularity at 0, so the singularity stays outside the interval. A shift of $\x$ "
        r"would move it inside: $\operatorname{Ei}$ goes to $-\infty$ on both sides of 0, so the function would keep "
        r"its sign at the bound next to the singularity.",
    )
    effect_of_c = ScalesX()
