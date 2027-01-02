"""This formula is a reciprocal power on an interval that starts near its pole, ``(d/x)^p - 0.5 + c``."""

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

from .helpers import power_axis


class NearPolePowerParamConditions(ParamConditionsEnum):
    """`NearPolePowerParamConditions` holds the conditions on the parameters of `NearPolePower`."""

    P_IS_POSITIVE = r"$\param{p} > 0$"
    D_IS_POSITIVE = r"$\param{d} > 0$"
    ROOT_IS_INSIDE_INTERVAL = r"$\param{d}^{\param{p}} < 0.5$, so that the root lies inside the interval"


class NearPolePower(Formula):
    """`NearPolePower` is the reciprocal power ``(d/x)^p - 0.5 + c`` on ``[d, 1]``.

    The reciprocal power ``x^(-p)`` has a pole at ``x = 0``. The function is decreasing and convex, and steepest at the
    lower bound.

    - ``p`` is the power, any value above 0.
    - ``d`` is the distance from the pole to the lower bound of the interval, above 0.

    The formula divides ``x^(-p)`` by its value at the lower bound, ``d^(-p)``, which gives ``(d/x)^p``. The power is
    then 1 at the lower bound for every ``p`` and ``d``, and the formula never computes ``d^(-p)``, which overflows
    float64 for a large ``p``.

    At ``c = 0`` the function is 0.5 at the lower bound and ``d^p - 0.5`` at the upper bound. A pair of ``p`` and
    ``d`` is valid only when ``d^p < 0.5``, so that the function has a root inside the interval.

    ``c`` adds to the function value, so the root lies at ``d*(0.5 - c)^(-1/p)``, the lower bound times a factor that
    nears 1 as ``p`` grows.
    """

    number = (2, 3, 4)
    name = "Near-pole power"
    stable_id = "cyhw5fvk"
    param_names = ("p", "d")
    param_conditions = (NearPolePowerParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, d: float) -> float:
        """Evaluate ``(d/x)^p - 0.5 + c``."""
        return (d / x) ** p - 0.5 + c

    def interval_bounds(self, p: float, d: float) -> tuple[float, float]:
        """Return the interval ``[d, 1]``."""
        return (d, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of a spread subset of the pairs of ``p`` from 10^-2 to 10^6 and ``d`` from 10^-12 to 1.

        `check_param_tuple_validity` drops the pairs of a low ``p`` and a large ``d``, whose root lies outside the
        interval.
        """
        return (
            ParamProductGrid(
                axes=(
                    power_axis(-2.0, 6.0),
                    ParamAxis("d", -12.0, 0.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=560,
                summary=(
                    "From functions that fall gradually to ones that drop almost at once next to the lower bound. Test "
                    "problems get harder as the interval starts closer to the pole."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = NearPolePowerParamConditions
        if not p > 0.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE)
        elif not d > 0.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_POSITIVE)
        elif not d**p < 0.5:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"p": 1.0, "d": 0.1}, x=0.2, c=0.0, expected=0.0),  # the root, at d*2^(1/p)
        FormulaTestCase.value(params={"p": 2.0, "d": 0.1}, x=0.1, c=0.0, expected=0.5),  # at the lower bound
        FormulaTestCase.value(params={"p": 2.0, "d": 0.1}, x=1.0, c=0.2, expected=-0.29),  # 0.01 - 0.5 + 0.2
        FormulaTestCase.invalid(params={"p": 0.1, "d": 0.1}),  # 0.1^0.1 is about 0.79, so no root in the interval
        FormulaTestCase.invalid(params={"p": 1.0, "d": 0.0}),  # the pole at the lower bound
        FormulaTestCase.invalid(params={"p": 1.0, "d": 1.0}),  # an interval of width 0
        FormulaTestCase.invalid(params={"p": 0.0, "d": 0.1}),
        FormulaTestCase.interval_bounds(params={"p": 1.0, "d": 0.1}, expected=(0.1, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class NearPolePowerPresentation(FormulaPresentation, formula=NearPolePower):
    """This class declares what a reader sees of `NearPolePower`."""

    param_presentations = (
        ParamPresentation("p", latex_symbol="p"),
        ParamPresentation("d", latex_symbol="d"),
    )
    expression = r"\left(\frac{\param{d}}{\x}\right)^{\param{p}} - 0.5 + \c"
    interval = r"[\param{d}, 1]"
    summary = r"A reciprocal power on an interval that starts near its pole, $\x = 0$."
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
