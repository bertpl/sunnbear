"""This formula is a signed power shifted up or down by ``c``, ``sign(x)*abs(x)^p + c``."""

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamConditionsEnum,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import signed_power

from .helpers import FINE_LOG10_POWER_STEP, power_axis


class SignedPower2ParamConditions(ParamConditionsEnum):
    """`SignedPower2ParamConditions` holds the conditions on the parameters of `SignedPower2`."""

    P_IS_POSITIVE = r"$\param{p} > 0$"


class SignedPower2(Formula):
    """`SignedPower2` is ``sign(x)*abs(x)^p + c`` on ``[-1, 1]``.

    The signed power ``sign(x)*abs(x)^p`` is the power of `SignedPower1`, whose class docstring describes it. At
    ``x = 0`` its slope is infinite below ``p = 1`` and 0 above ``p = 1``.

    ``p`` is the power, any value above 0.

    ``c`` adds to the function value, while in `SignedPower1` ``c`` shifts x. The root then lies at
    ``-sign(c)*abs(c)^(1/p)``, away from 0, and it is a simple root for every ``c`` but 0.

    The infinite or zero slope stays at ``x = 0``, away from the root, so a solver may evaluate f near 0 before it
    reaches the root.

    At ``c = 0`` the function passes through ``(-1, -1)`` and ``(1, 1)`` for every ``p``, so the calibrated range of
    ``c`` is the same for all of the formula's test problems.
    """

    number = (2, 3, 2)
    name = "Signed power 2"
    stable_id = "r8am86mt"
    param_names = ("p",)
    param_conditions = (SignedPower2ParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float) -> float:
        """Evaluate ``sign(x)*abs(x)^p + c``."""
        return signed_power(x, p) + c

    def interval_bounds(self, p: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``, which every parameter tuple shares."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps ``p`` from 10^-6 to 10^6, the sweep of `SignedPower1`.

        At the low end the function is close to the step ``sign(x) + c``, and its root lies next to 0. At the high end
        the function equals ``c`` on nearly all of the interval, and its root lies next to a bound, except at ``c = 0``.

        ``log10(p)`` runs in steps of `FINE_LOG10_POWER_STEP`, because the benchmark suites pick this formula's
        candidates far more often than a random draw within each difficulty bin would.
        """
        return (
            ParamProductGrid(
                axes=(power_axis(-6.0, 6.0, log10_power_step=FINE_LOG10_POWER_STEP),),
                summary=(
                    "From almost a jump, through nearly a straight line, to nearly flat except next to the bounds. "
                    "Test problems get harder away from the straight line, most of all toward the jump."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SignedPower2ParamConditions
        if not p > 0.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"p": 2.0}, x=0.5, c=0.0, expected=0.25),
        FormulaTestCase.value(params={"p": 2.0}, x=-0.5, c=0.0, expected=-0.25),  # the sign of x
        FormulaTestCase.value(params={"p": 0.5}, x=0.25, c=0.1, expected=0.6),  # c shifts the value
        FormulaTestCase.value(params={"p": 0.5}, x=-0.25, c=0.5, expected=0.0),  # the root, at -abs(c)^(1/p)
        FormulaTestCase.invalid(params={"p": 0.0}),
        FormulaTestCase.invalid(params={"p": -2.0}),
        FormulaTestCase.interval_bounds(params={"p": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SignedPower2Presentation(FormulaPresentation, formula=SignedPower2):
    """This class declares what a reader sees of `SignedPower2`."""

    param_presentations = (ParamPresentation("p", latex_symbol="p"),)
    expression = r"\signedpower{\x}{\param{p}} + \c"
    interval = "[-1, 1]"
    summary = (
        r"A signed power whose root lies $|\c|^{1/\param{p}}$ from $\x = 0$, where the slope is infinite for "
        r"$\param{p} < 1$ and zero for $\param{p} > 1$."
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
