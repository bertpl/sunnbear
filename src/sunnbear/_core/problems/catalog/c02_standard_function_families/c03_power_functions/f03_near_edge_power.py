"""This formula is a power on an interval that starts at or near the edge of the power's domain, ``x^p - 0.5 + c``."""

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

from .helpers import FINE_LOG10_POWER_STEP, power_axis

LOWEST_LOG10_POWER = -2.0


class NearEdgePowerParamConditions(ParamConditionsEnum):
    """`NearEdgePowerParamConditions` holds the conditions on the parameters of `NearEdgePower`."""

    P_IS_POSITIVE = r"$\param{p} > 0$"
    D_IS_NOT_NEGATIVE = r"$\param{d} \ge 0$"
    ROOT_IS_INSIDE_INTERVAL = r"$\param{d}^{\param{p}} < 0.5$, so that the root lies inside the interval"


class NearEdgePower(Formula):
    """`NearEdgePower` is the power ``x^p - 0.5 + c`` on ``[d, 1]``.

    The edge is the edge of the power's domain, ``x = 0``: for a ``p`` that is not an integer, ``x^p`` has no real
    value at a negative x.

    - ``p`` is the power, any value above 0. Below ``p = 1`` the function is a root function such as the square root,
      whose slope grows without limit toward the edge. Above ``p = 1`` the function is flat at the edge.
    - ``d`` is the distance from the edge to the lower bound of the interval, 0 or more.

    At ``c = 0`` the function is 0.5 at the upper bound and ``d^p - 0.5`` at the lower bound. A pair of ``p`` and
    ``d`` is valid only when ``d^p < 0.5``, so that the function has a root inside the interval.

    ``c`` adds to the function value, so the root lies at ``(0.5 - c)^(1/p)``. For a small ``p`` the root lies next
    to the edge, and for a large ``p`` next to the upper bound.
    """

    number = (2, 3, 3)
    name = "Near-edge power"
    stable_id = "df7hgnzq"
    param_names = ("p", "d")
    param_conditions = (NearEdgePowerParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, d: float) -> float:
        """Evaluate ``x^p - 0.5 + c``."""
        return x**p - 0.5 + c

    def interval_bounds(self, p: float, d: float) -> tuple[float, float]:
        """Return the interval ``[d, 1]``."""
        return (d, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: one for the interval that starts at the edge, and one for the intervals that start near it.

        - At the edge: ``d = 0``, with ``p`` up to 10^6.
        - Near the edge: ``d`` from 10^-9 to 10^-1, with ``p`` up to 1. Above ``p = 1`` the function is flat near the
          edge, so a small ``d`` barely changes it.

        The near-edge recipe is kept small: ``d`` takes only whole decades, and only part of the combinations is kept.
        The reason is that the benchmark suites pick far fewer candidates from this recipe than a random draw within
        each difficulty bin would.

        Both recipes start ``p`` at the same round value, ``10^LOWEST_LOG10_POWER``, and step ``log10(p)`` by
        `FINE_LOG10_POWER_STEP`, because in this formula the number of evaluations that the solvers need changes more
        per step of ``p`` than in most formulas of the category.
        """
        zero_distance_axis = ParamAxis("d", 0.0, 0.0, 1.0)
        return (
            ParamProductGrid(
                axes=(power_axis(LOWEST_LOG10_POWER, 6.0, log10_power_step=FINE_LOG10_POWER_STEP), zero_distance_axis),
                summary=(
                    "The interval starts at the domain's edge. The functions range from very steep to very flat there."
                ),
            ),
            ParamProductGrid(
                axes=(
                    power_axis(LOWEST_LOG10_POWER, 0.0, log10_power_step=FINE_LOG10_POWER_STEP),
                    ParamAxis("d", -9.0, -1.0, 1.0, ParamNotation.POW10),
                ),
                n_tuples=100,
                summary=(
                    "The interval starts just inside the edge, which limits the steepness there. Functions that are "
                    "flat at the edge are left out, because starting the interval just inside "
                    "the edge barely changes them."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = NearEdgePowerParamConditions
        if not p > 0.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE)
        elif not d >= 0.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_NOT_NEGATIVE)
        elif not d**p < 0.5:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"p": 0.5, "d": 0.0}, x=0.25, c=0.0, expected=0.0),  # the root, at 0.5^(1/p)
        FormulaTestCase.value(params={"p": 2.0, "d": 0.0}, x=0.5, c=0.1, expected=-0.15),  # c shifts the value
        FormulaTestCase.value(params={"p": 0.5, "d": 0.0}, x=0.0, c=0.0, expected=-0.5),  # at the edge
        FormulaTestCase.value(params={"p": 1.0, "d": 0.1}, x=1.0, c=0.0, expected=0.5),  # at the upper bound
        FormulaTestCase.invalid(params={"p": 0.1, "d": 0.1}),  # 0.1^0.1 is about 0.79, so no root in the interval
        FormulaTestCase.invalid(params={"p": 0.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"p": 1.0, "d": -0.1}),
        FormulaTestCase.interval_bounds(params={"p": 2.0, "d": 0.0}, expected=(0.0, 1.0)),
        FormulaTestCase.interval_bounds(params={"p": 1.0, "d": 0.1}, expected=(0.1, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class NearEdgePowerPresentation(FormulaPresentation, formula=NearEdgePower):
    """This class declares what a reader sees of `NearEdgePower`."""

    param_presentations = (
        ParamPresentation("p", latex_symbol="p"),
        ParamPresentation("d", latex_symbol="d"),
    )
    expression = r"\x^{\param{p}} - 0.5 + \c"
    interval = r"[\param{d}, 1]"
    summary = r"A power on an interval that starts at or near the edge of its domain, $\x = 0$."
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
