"""This formula is a signed reciprocal power: ``sign(u)*abs(u)^(-p)``, with a pole at ``u = x - c/(1 + p) = 0``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamConditionsEnum,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import FINE_LOG10_POWER_STEP, power_axis

# The function's absolute value never exceeds this limit: next to the pole, where ``abs(u)^(-p)`` would exceed this
# limit, the function returns this limit with the sign of ``u``.
#
# The value is far below float64's largest value on purpose: a solver multiplies function values and their
# differences, and a product of 3 differences of values of this size is still finite.
MAX_ABS_VALUE = 1e100


class SignedReciprocalPowerParamConditions(ParamConditionsEnum):
    """`SignedReciprocalPowerParamConditions` holds the conditions on the parameters of `SignedReciprocalPower`."""

    P_IS_POSITIVE = r"$\param{p} > 0$"


class SignedReciprocalPower(Formula):
    """`SignedReciprocalPower` is ``sign(u)*abs(u)^(-p)`` with ``u = x - c/(1 + p)``, on ``[-1, 1]``.

    The function has a pole at ``u = 0``, where it jumps from negative to positive values. It has no root: the sign
    change in its interval is the pole, which a solver then converges to.

    ``p`` is the power, any value above 0.

    ``c`` shifts x by ``c/(1 + p)``, as in `SignedPower1`, whose class docstring gives the reason for the divisor. The
    pole lies at ``x = c/(1 + p)``.

    The function returns a finite value everywhere:

    - at ``u = 0`` it returns 0;
    - where ``abs(u)^(-p)`` exceeds `MAX_ABS_VALUE`, it returns `MAX_ABS_VALUE` with the sign of ``u``. The function
      is therefore flat within ``MAX_ABS_VALUE^(-1/p)`` of the pole, a distance that grows with ``p``.
    """

    number = (2, 3, 5)
    name = "Signed reciprocal power"
    stable_id = "s2t1pn1w"
    param_names = ("p",)
    param_conditions = (SignedReciprocalPowerParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float) -> float:
        """Evaluate ``sign(u)*abs(u)^(-p)`` at ``u = x - c/(1 + p)``, limited to `MAX_ABS_VALUE`, and 0 at ``u = 0``.

        The function computes ``abs(u)^p``, which underflows to 0 next to the pole, and divides by it only where the
        quotient stays within `MAX_ABS_VALUE`. Computing ``abs(u)^(-p)`` directly would overflow next to the pole.
        """
        u = x - c / (1.0 + p)
        if u == 0.0:
            return 0.0
        else:
            abs_u_to_p = abs(u) ** p
            if abs_u_to_p * MAX_ABS_VALUE < 1.0:
                return math.copysign(MAX_ABS_VALUE, u)
            else:
                return math.copysign(1.0 / abs_u_to_p, u)

    def interval_bounds(self, p: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``, which every parameter tuple shares."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps ``p`` from 10^-3 to 10^3.

        At the low end the function is close to the step ``sign(u)``. At the high end its absolute value is
        `MAX_ABS_VALUE` on most of the interval.

        ``log10(p)`` runs in steps of `FINE_LOG10_POWER_STEP`, because in this formula the number of evaluations that
        the solvers need changes more per step of ``p`` than in most formulas of the category.
        """
        return (
            ParamProductGrid(
                axes=(power_axis(-3.0, 3.0, log10_power_step=FINE_LOG10_POWER_STEP),),
                summary=(
                    "From almost a step to a pole so strong that the function is capped over most of the interval. The "
                    "hardest test problems lie in between."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SignedReciprocalPowerParamConditions
        if not p > 0.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"p": 1.0}, x=0.5, c=0.0, expected=2.0),
        FormulaTestCase.value(params={"p": 2.0}, x=-0.5, c=0.0, expected=-4.0),  # the sign of u
        FormulaTestCase.value(params={"p": 1.0}, x=0.5, c=0.5, expected=4.0),  # u = 0.5 - 0.5/2
        FormulaTestCase.value(params={"p": 1.0}, x=0.25, c=0.5, expected=0.0),  # at the pole
        FormulaTestCase.value(params={"p": 100.0}, x=0.01, c=0.0, expected=MAX_ABS_VALUE),  # 0.01^-100 is 1e200
        FormulaTestCase.value(params={"p": 100.0}, x=-0.01, c=0.0, expected=-MAX_ABS_VALUE),
        FormulaTestCase.invalid(params={"p": 0.0}),
        FormulaTestCase.invalid(params={"p": -2.0}),
        FormulaTestCase.interval_bounds(params={"p": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SignedReciprocalPowerPresentation(FormulaPresentation, formula=SignedReciprocalPower):
    """This class declares what a reader sees of `SignedReciprocalPower`."""

    param_presentations = (ParamPresentation("p", latex_symbol="p"),)
    definitions = ((r"\tmp{u}", r"\x - \frac{\c}{1 + \param{p}}"),)
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } \tmp{u} = 0 \\ "
        r"\operatorname{sgn}(\tmp{u}) \min\left(|\tmp{u}|^{-\param{p}}, 10^{100}\right) & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = "A signed reciprocal power, whose sign change is a pole, not a root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda p: 1.0 / (1.0 + p))
