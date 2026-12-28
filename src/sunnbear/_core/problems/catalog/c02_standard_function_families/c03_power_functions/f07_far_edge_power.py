"""This formula is a power whose domain ends beyond the upper bound, ``(d/p)*(1 - (1 - u/d)^p)`` with ``u = x - c``."""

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import FINE_LOG10_POWER_STEP, power_axis


class FarEdgePowerParamConditions(ParamConditionsEnum):
    """`FarEdgePowerParamConditions` holds the conditions on the parameters of `FarEdgePower`."""

    P_IS_POSITIVE_AND_NOT_1 = (
        r"$\param{p} > 0$ and $\param{p} \ne 1$, because at $\param{p} = 1$, $f$ is the straight line $\tmp{u}$"
    )
    EDGE_LIES_RIGHT_OF_INTERVAL = (
        r"$\param{d} > 1$, so that at $\c = 0$ the edge of the domain lies right of the interval"
    )


class FarEdgePower(Formula):
    """`FarEdgePower` is ``(d/p)*(1 - (1 - u/d)^p)`` with ``u = x - c``, on ``[-1, 1]``.

    It is the power ``t^p`` of ``t = 1 - u/d``, scaled to slope 1 at its root ``u = 0``. The edge of the power's
    domain, ``t = 0``, lies a distance ``d`` right of the root, outside the interval at ``c = 0``.

    The edge lies right of the root because, with the edge on that side, the solvers need the fewest evaluations at
    ``p = 1/2``, the square root. The related `NearEdgePower` is a power on an interval that starts at or just inside
    the edge of its domain.

    - ``p`` is the power, any value above 0 other than 1:
      - below 1, the slope of f is infinite at the edge;
      - above 1, f is flat at the edge;
      - at 1, f is the line ``u``.
    - ``d`` is the distance from the root to the edge, any value above 1. At a large ``d``, f is almost a straight line
      on the interval.

    At ``p = 1/2``, f equals ``2*u/(1 + sqrt(1 - u/d))``, which solves ``u = f - f^2/(4*d)`` for f. The graph of that
    equation is a parabola that opens sideways.

    f is computed as ``-(d/p)*expm1(p*log1p(-u/d))``, which keeps full precision next to the root. At and right of the
    edge, f is NaN. For a ``d`` close to 1, the calibrated range of ``c`` therefore keeps the edge outside the
    interval.

    ``c`` shifts x by ``c``, so the root lies at ``x = c``.
    """

    number = (2, 3, 7)
    name = "Far-edge power"
    stable_id = "ic6t1mw2"
    param_names = ("p", "d")
    param_conditions = (FarEdgePowerParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, d: float) -> float:
        """Evaluate ``(d/p)*(1 - (1 - u/d)^p)`` without cancellation next to the root; NaN at and right of the edge."""
        u_over_d = (x - c) / d
        if u_over_d >= 1.0:
            return math.nan
        else:
            return -(d / p) * math.expm1(p * math.log1p(-u_over_d))

    def interval_bounds(self, p: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes of the square root, for ``d`` from 10^7 on and for ``d`` up to 10^7, and 1 of other powers.

        From ``d = 10^7`` on, the square root is nearly a line. The recipe of those distances takes fine steps of ``d``,
        because the solvers' evaluation counts rise over a range of ``d`` only a few tenths of a decade wide.
        """
        square_root_power_axis = ParamAxis("p", 0.5, 0.5, 1.0)
        return (
            ParamProductGrid(
                axes=(square_root_power_axis, ParamAxis("d", 7.0, 9.0, 0.02, ParamNotation.POW10)),
                summary=(
                    "Square roots that are almost exactly straight lines, among the easiest test problems of the "
                    "catalog."
                ),
            ),
            ParamProductGrid(
                axes=(square_root_power_axis, ParamAxis("d", 0.0, 7.0, 0.1, ParamNotation.POW10)),
                summary=(
                    "Square roots from clearly curved to almost a straight line. The straighter they are, the easier "
                    "the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    power_axis(-1.0, 2.0, log10_power_step=FINE_LOG10_POWER_STEP),
                    ParamAxis("d", 0.0, 2.0, 0.1, ParamNotation.POW10),
                ),
                n_tuples=150,
                summary=(
                    "Powers other than the square root, from almost a straight line to strongly curved. The most "
                    "curved ones are the hardest test problems of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = FarEdgePowerParamConditions
        if not (p > 0.0 and p != 1.0):
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE_AND_NOT_1)
        elif not d > 1.0:
            return ParamTupleValidity.new_invalid(conditions.EDGE_LIES_RIGHT_OF_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"p": 0.5, "d": 2.0}, x=0.0, c=0.0, expected=0.0),  # the root
        # at the upper bound
        FormulaTestCase.value(
            params={"p": 0.5, "d": 2.0}, x=1.0, c=0.0, expected=4.0 * (1.0 - math.sqrt(0.5)), rtol=1e-14
        ),
        # at the lower bound
        FormulaTestCase.value(
            params={"p": 0.5, "d": 2.0}, x=-1.0, c=0.0, expected=4.0 * (1.0 - math.sqrt(1.5)), rtol=1e-14
        ),
        # at p = 2, f is u - u^2/(2*d)
        FormulaTestCase.value(params={"p": 2.0, "d": 2.0}, x=1.0, c=0.0, expected=0.75, rtol=1e-14),
        FormulaTestCase.value(params={"p": 0.5, "d": 2.0}, x=0.5, c=0.5, expected=0.0),  # c shifts the root
        FormulaTestCase.value(params={"p": 0.5, "d": 2.0}, x=1.0, c=-1.0, expected=math.nan),  # at the edge
        FormulaTestCase.invalid(params={"p": 0.0, "d": 2.0}),
        FormulaTestCase.invalid(params={"p": 1.0, "d": 2.0}),  # the line u
        FormulaTestCase.invalid(params={"p": 0.5, "d": 1.0}),  # the edge at the upper bound
        FormulaTestCase.interval_bounds(params={"p": 0.5, "d": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class FarEdgePowerPresentation(FormulaPresentation, formula=FarEdgePower):
    """This class declares what a reader sees of `FarEdgePower`."""

    param_presentations = (
        ParamPresentation("p", latex_symbol="p", meaning="The power."),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The distance from the root to the edge of the power's domain, which lies right of the root.",
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\frac{\param{d}}{\param{p}} \left(1 - \left(1 - \frac{\tmp{u}}{\param{d}}\right)^{\param{p}}\right)"
    interval = "[-1, 1]"
    summary = (
        "A power whose domain ends beyond the upper bound, scaled to slope 1 at its root: nearly a straight line when "
        "that edge is far away."
    )
    notes = (
        'The related formula "Near-edge power" is a power on an interval that starts at or just inside the edge of its '
        "domain.",
        r"At $\param{p} = \frac{1}{2}$, $f$ equals $$\frac{2 \tmp{u}}{1 + \sqrt{1 - \tmp{u} / \param{d}}},$$ the "
        r"solution of $\tmp{u} = f - \frac{f^2}{4 \param{d}}$ for $f$. The graph of that equation is a parabola that "
        r"opens sideways.",
        r"The formula computes $f$ as $$-\frac{\param{d}}{\param{p}} \left(\exp\left(\param{p} \ln\left(1 - "
        r"\frac{\tmp{u}}{\param{d}}\right)\right) - 1\right),$$ with $\exp(\cdot) - 1$ and $\ln(1 + \cdot)$ each "
        r"computed by a single function, so that $f$ keeps full precision next to its root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
