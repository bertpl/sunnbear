"""This formula is a reciprocal power with its root far from its pole, ``(sqrt(d)/x)^p - 1 + c``."""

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

from .helpers import FINE_LOG10_POWER_STEP, power_axis

# ``c`` adds to the function value. Where f is higher than this at the lower bound, no ``c`` that candidate validation
# tries changes f noticeably there, so candidate validation finds no lower end for the range of ``c``.
_HIGHEST_VALUE_AT_LOWER_BOUND = 2.0**96


class FarRootReciprocalPowerParamConditions(ParamConditionsEnum):
    """`FarRootReciprocalPowerParamConditions` holds the conditions on the parameters of `FarRootReciprocalPower`."""

    P_IS_POSITIVE = r"$\param{p} > 0$"
    D_IS_BETWEEN_0_AND_1 = r"$0 < \param{d} < 1$"
    VALUE_AT_LOWER_BOUND_IS_LIMITED = (
        r"$\param{d}^{-\param{p}/2} \le 2^{96}$, because where $f$ is higher at the lower bound, $\c$ is too small to "
        r"change it noticeably there, so the range of $\c$ has no lower end"
    )


class FarRootReciprocalPower(Formula):
    """`FarRootReciprocalPower` is the reciprocal power ``(sqrt(d)/x)^p - 1 + c`` on ``[d, 1]``.

    The reciprocal power ``x^(-p)`` has a pole at ``x = 0``. The formula
    divides ``x^(-p)`` by its value at ``sqrt(d)``, the geometric middle of the interval, and subtracts 1, so that at
    ``c = 0`` the root lies at ``sqrt(d)``.

    On a logarithmic scale of x, that root lies halfway between ``d`` and 1, far from the lower bound next to the pole.
    In `NearPolePower`, the root lies closer to the lower bound for a larger ``p``.

    - ``p`` is the power, any value above 0.
    - ``d`` is the distance from the pole to the lower bound of the interval, between 0 and 1.

    A tuple is valid only when ``d^(-p/2)``, about the function's value at the lower bound, is at most
    `_HIGHEST_VALUE_AT_LOWER_BOUND`.

    Replacing ``sqrt(d)`` in the formula by another root ``r`` gives ``(r/sqrt(d))^p`` times the function at
    ``c = 1 - (sqrt(d)/r)^p``, so the formula has no parameter for the root's position.

    ``c`` adds to the function value, so the root lies at ``sqrt(d)*(1 - c)^(-1/p)``.
    """

    number = (2, 3, 6)
    name = "Far-root reciprocal power"
    stable_id = "gka7o93y"
    param_names = ("p", "d")
    param_conditions = (FarRootReciprocalPowerParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, d: float) -> float:
        """Evaluate ``(sqrt(d)/x)^p - 1 + c`` as ``expm1(p*log(sqrt(d)/x)) + c``.

        Next to the root at ``c = 0``, ``(sqrt(d)/x)^p`` is close to 1, and subtracting 1 would cancel its leading
        digits.
        """
        return math.expm1(p * math.log(math.sqrt(d) / x)) + c

    def interval_bounds(self, p: float, d: float) -> tuple[float, float]:
        """Return the interval ``[d, 1]``."""
        return (d, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of a spread subset of the pairs of ``p`` from 10^-1 to 10 and ``d`` from 10^-12 to 1.

        As ``p`` falls, ``(sqrt(d)/x)^p - 1`` nears ``p*log(sqrt(d)/x)``, which has the same shape for every ``p``, so a
        ``p`` below 10^-1 would add little variety, except at an extremely small ``d``. As ``p`` rises, fewer values of
        ``d`` are valid.

        ``log10(p)`` runs in steps of `FINE_LOG10_POWER_STEP`, because a `ParamSubsetGrid` may hold at most a quarter of
        the pairs of its axes, and with `LOG10_POWER_STEP` that quarter would be smaller than this recipe's `n_tuples`.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    power_axis(-1.0, 1.0, log10_power_step=FINE_LOG10_POWER_STEP),
                    ParamAxis("d", -12.0, 0.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=310,
                summary=(
                    "The height from which the function drops to its root ranges from modest to enormous. Test "
                    "problems get harder as the interval starts closer to the pole. A lower power would hardly change "
                    "the function's shape, and a higher one is only valid further from the pole."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = FarRootReciprocalPowerParamConditions
        if not p > 0.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE)
        elif not 0.0 < d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_BETWEEN_0_AND_1)
        elif not -0.5 * p * math.log2(d) <= math.log2(_HIGHEST_VALUE_AT_LOWER_BOUND):
            return ParamTupleValidity.new_invalid(conditions.VALUE_AT_LOWER_BOUND_IS_LIMITED)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"p": 1.0, "d": 0.01}, x=0.1, c=0.0, expected=0.0),  # the root, at sqrt(d)
        FormulaTestCase.value(params={"p": 1.0, "d": 0.01}, x=0.01, c=0.0, expected=9.0),  # at the lower bound
        FormulaTestCase.value(params={"p": 2.0, "d": 0.01}, x=1.0, c=0.5, expected=-0.49),  # 0.01 - 1 + 0.5
        FormulaTestCase.invalid(params={"p": 0.0, "d": 0.01}),
        FormulaTestCase.invalid(params={"p": 1.0, "d": 0.0}),  # the pole at the lower bound
        FormulaTestCase.invalid(params={"p": 1.0, "d": 1.0}),  # an interval of width 0
        FormulaTestCase.invalid(params={"p": 10.0, "d": 1e-6}),  # f is about 1e30 at the lower bound
        FormulaTestCase.interval_bounds(params={"p": 1.0, "d": 0.01}, expected=(0.01, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class FarRootReciprocalPowerPresentation(FormulaPresentation, formula=FarRootReciprocalPower):
    """This class declares what a reader sees of `FarRootReciprocalPower`."""

    param_presentations = (
        ParamPresentation("p", latex_symbol="p"),
        ParamPresentation("d", latex_symbol="d"),
    )
    expression = r"\left(\frac{\sqrt{\param{d}}}{\x}\right)^{\param{p}} - 1 + \c"
    interval = r"[\param{d}, 1]"
    summary = (
        r"A reciprocal power on an interval that starts near its pole, $\x = 0$, scaled to 1 at the interval's "
        r"geometric middle, $\x = \sqrt{\param{d}}$, minus 1."
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
