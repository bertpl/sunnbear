"""This formula is the split power of ``g = x - c/(2 + q_pos)``, plus a tiny linear term."""

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.floats import TINY_LINEAR_TERM_SLOPE
from sunnbear._core.utils.math_functions import split_power


class SplitPowerLinear(Formula):
    """`SplitPowerLinear` is the `split_power` of ``g = x - c/(2 + q_pos)`` plus a tiny linear term, on ``[-1, 1]``.

    The split power is ``g^(1 + q_pos)`` right of the root and ``-abs(g)^(1 + q_neg)`` left of it. ``q_pos`` and
    ``q_neg`` are the departures of the 2 powers from 1:

    - a positive departure gives a flat side of the root;
    - a negative departure gives a steep side, with an infinite slope at the root.

    ``q_neg`` lies above -1, so that both powers are positive, and below ``q_pos``, so that the larger power lies right
    of the root.

    The linear term ``TINY_LINEAR_TERM_SLOPE*g`` keeps the function from being exactly 0 next to its root, where a large
    power of ``abs(g)`` underflows, as `SignedPower1` explains for the same term.

    ``c`` shifts x, so the root lies at ``x = c/(2 + q_pos)``.

    The shift keeps the calibrated range of ``c`` from shrinking as the larger power grows. It follows `SignedPower1`,
    which shifts x by ``c/(1 + p)`` for its power ``p``: with ``p = 1 + q_pos``, the function's value at the upper
    bound ``x = 1`` is ``(1 - c/(2 + q_pos))^(1 + q_pos)``, about ``exp(-c)`` for a large ``q_pos``.
    """

    number = (3, 1, 1, 2)
    name = "Split power - linear"
    param_names = ("q_pos", "q_neg")

    @staticmethod
    def parametrized_fun(x: float, c: float, q_pos: float, q_neg: float) -> float:
        """Evaluate the split power of ``g = x - c/(2 + q_pos)``, plus the linear term."""
        g = x - c / (2.0 + q_pos)
        return split_power(g, p_neg=1.0 + q_neg, p_pos=1.0 + q_pos) + TINY_LINEAR_TERM_SLOPE * g

    def interval_bounds(self, q_pos: float, q_neg: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes, 2 with a single nonzero departure and 2 with 2 nonzero departures.

        - The 2 recipes with a single nonzero departure start at 10^-9.5: below it, the function is linear, within
          float64's precision, at more than `MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F` of the values of ``c`` that candidate
          validation tests, so validation rejects it.
        - The 2 recipes with 2 nonzero departures combine large powers right of the root with powers left of it that are
          close to 1 or smaller than 1. A flat side with a steep side gives the highest evaluation counts of the 4
          recipes.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("q_pos", -9.5, 1.4, 0.1, ParamNotation.POW10),
                    ParamAxis("q_neg", 0.0, 0.0, 1.0),
                ),
                summary=(
                    r"1 flat side: $\param{q_pos}$ from $10^{-9.5}$, the smallest departure at which the function is "
                    r"not too close to a straight line, to $10^{1.4}$, at $\param{q_neg} = 0$."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q_pos", 0.0, 0.0, 1.0),
                    ParamAxis("q_neg", -9.5, -0.1, 0.1, ParamNotation.NEG_POW10),
                ),
                summary=(
                    r"1 steep side: $\param{q_neg}$ from $-10^{-9.5}$, the smallest departure at which the function "
                    r"is not too close to a straight line, to $-10^{-0.1}$, at $\param{q_pos} = 0$."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q_pos", 0.0, 1.4, 0.2, ParamNotation.POW10),
                    ParamAxis("q_neg", -2.0, -0.2, 0.2, ParamNotation.POW10),
                ),
                summary=(
                    r"2 flat sides: $\param{q_pos}$ from 1 to $10^{1.4}$, combined with $\param{q_neg}$ from "
                    r"$10^{-2}$ to $10^{-0.2}$."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q_pos", 0.0, 1.4, 0.2, ParamNotation.POW10),
                    ParamAxis("q_neg", -1.0, -0.1, 0.1, ParamNotation.NEG_POW10),
                ),
                summary=(
                    r"A flat side with a steep side: $\param{q_pos}$ from 1 to $10^{1.4}$, combined with "
                    r"$\param{q_neg}$ from $-10^{-1}$ to $-10^{-0.1}$."
                ),
            ),
        )

    def is_param_tuple_valid(self, q_pos: float, q_neg: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return -1.0 < q_neg < q_pos

    test_cases = (
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0}, x=0.5, c=0.0, expected=0.25),  # right: g^2
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0}, x=-0.5, c=0.0, expected=-0.5),  # left: g
        FormulaTestCase.value(params={"q_pos": 2.0, "q_neg": -0.5}, x=-0.25, c=0.0, expected=-0.5),  # left: -sqrt(-g)
        FormulaTestCase.value(params={"q_pos": 2.0, "q_neg": 0.0}, x=1.0, c=2.0, expected=0.125),  # g = 1 - 2/4
        FormulaTestCase.value(params={"q_pos": 2.0, "q_neg": 0.0}, x=0.5, c=2.0, expected=0.0),  # the root
        # 0.5^2001 underflows to 0, so only the linear term is left
        FormulaTestCase.value(
            params={"q_pos": 2000.0, "q_neg": 0.0},
            x=0.5,
            c=0.0,
            expected=0.5 * TINY_LINEAR_TERM_SLOPE,
            rtol=1e-12,
            atol=0.0,
        ),
        FormulaTestCase.invalid(params={"q_pos": 0.5, "q_neg": 0.5}),  # equal departures: no split
        FormulaTestCase.invalid(params={"q_pos": 0.0, "q_neg": 0.5}),  # the larger power left of the root
        FormulaTestCase.invalid(params={"q_pos": 0.0, "q_neg": -1.0}),  # a power of 0 left of the root
        FormulaTestCase.interval_bounds(params={"q_pos": 1.0, "q_neg": 0.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SplitPowerLinearPresentation(FormulaPresentation, formula=SplitPowerLinear):
    """This class declares what a reader sees of `SplitPowerLinear`."""

    param_presentations = (
        ParamPresentation(
            "q_pos",
            latex_symbol="q_{+}",
            meaning=r"The departure from 1 of the power right of the root, where $\tmp{g}$ is positive.",
        ),
        ParamPresentation(
            "q_neg",
            latex_symbol="q_{-}",
            meaning=r"The departure from 1 of the power left of the root, where $\tmp{g}$ is negative.",
        ),
    )
    definitions = ((r"\tmp{g}", r"\x - \frac{\c}{2 + \param{q_pos}}"),)
    expression = r"\splitpower{\tmp{g}}{1 + \param{q_neg}}{1 + \param{q_pos}} + 2^{-918} \, \tmp{g}"
    interval = "[-1, 1]"
    summary = (
        "A root with a different power on each side, so that each side can be flat, steep or nearly straight on its "
        "own."
    )
    notes = (
        r"The term $2^{-918} \, \tmp{g}$ keeps the function from being exactly 0 next to its root, where a large "
        r"power of $|\tmp{g}|$ underflows to 0.",
        r"A larger power left of the root gives the mirror image, with $\x$, $f$ and $\c$ negated, so "
        r"$\param{q_neg} < \param{q_pos}$.",
    )
    param_conditions = (r"$-1 < \param{q_neg} < \param{q_pos}$",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda q_pos: 1.0 / (2.0 + q_pos))
