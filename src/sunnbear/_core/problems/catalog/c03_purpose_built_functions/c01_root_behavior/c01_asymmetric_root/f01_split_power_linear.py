"""This formula is the split power of ``u = x - c/(2 + q_pos)``, plus a tiny linear term."""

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
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE, split_power, tiny_linear_term


class SplitPowerLinearParamConditions(ParamConditionsEnum):
    """`SplitPowerLinearParamConditions` holds the conditions on the parameters of `SplitPowerLinear`."""

    Q_NEG_LIES_BETWEEN_MINUS_1_AND_Q_POS = r"$-1 < \param{q_neg} < \param{q_pos}$"


class SplitPowerLinear(Formula):
    """`SplitPowerLinear` is the `split_power` of ``u = x - c/(2 + q_pos)`` plus a tiny linear term, on ``[-1, 1]``.

    The split power is ``u^(1 + q_pos)`` right of the root and ``-abs(u)^(1 + q_neg)`` left of it. ``q_pos`` and
    ``q_neg`` are the departures of the 2 powers from 1:

    - a positive departure gives a flat side of the root;
    - a negative departure gives a steep side, with an infinite slope at the root.

    ``q_neg`` lies above -1, so that both powers are positive, and below ``q_pos``, so that the larger power lies right
    of the root.

    The linear term ``TINY_LINEAR_TERM_SLOPE*u`` keeps the function from being exactly 0 next to its root, where a large
    power of ``abs(u)`` underflows, as `SignedPower1` explains for the same term.

    ``c`` shifts x, so the root lies at ``x = c/(2 + q_pos)``.

    The shift keeps the calibrated range of ``c`` from shrinking as the larger power grows. It follows `SignedPower1`,
    which shifts x by ``c/(1 + p)`` for its power ``p``: with ``p = 1 + q_pos``, the function's value at the upper
    bound ``x = 1`` is ``(1 - c/(2 + q_pos))^(1 + q_pos)``, about ``exp(-c)`` for a large ``q_pos``.
    """

    number = (3, 1, 1, 1)
    name = "Split power - linear"
    stable_id = "qz8i5olm"
    param_names = ("q_pos", "q_neg")
    param_conditions = (SplitPowerLinearParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, q_pos: float, q_neg: float) -> float:
        """Evaluate the split power of ``u = x - c/(2 + q_pos)``, plus the linear term."""
        u = x - c / (2.0 + q_pos)
        return split_power(u, p_neg=1.0 + q_neg, p_pos=1.0 + q_pos) + tiny_linear_term(u)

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
                    "A root with 1 flat side and 1 straight side, from almost a straight line to a very flat side. The "
                    "difficulty rises with the flatness, and levels off toward the flattest sides."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q_pos", 0.0, 0.0, 1.0),
                    ParamAxis("q_neg", -9.5, -0.1, 0.1, ParamNotation.NEG_POW10),
                ),
                summary=(
                    "A root with 1 steep side and 1 straight side, from almost a straight line to a very steep side. A "
                    "very steep side adds far less difficulty than a very flat one."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q_pos", 0.0, 1.4, 0.1, ParamNotation.POW10),
                    ParamAxis("q_neg", -2.0, -0.2, 0.1, ParamNotation.POW10),
                ),
                n_tuples=80,
                summary="A root with a slightly to moderately flat left side and a moderately to very flat right side.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q_pos", 0.0, 1.4, 0.1, ParamNotation.POW10),
                    ParamAxis("q_neg", -1.0, -0.1, 0.05, ParamNotation.NEG_POW10),
                ),
                n_tuples=80,
                summary=(
                    "A root with a steep left side and a moderately to very flat right side. This gives the hardest "
                    "test problems of this formula, and the flatter the right side, the harder they get."
                ),
            ),
        )

    def check_param_tuple_validity(self, q_pos: float, q_neg: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SplitPowerLinearParamConditions
        if not -1.0 < q_neg < q_pos:
            return ParamTupleValidity.new_invalid(conditions.Q_NEG_LIES_BETWEEN_MINUS_1_AND_Q_POS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0}, x=0.5, c=0.0, expected=0.25),  # right: u^2
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0}, x=-0.5, c=0.0, expected=-0.5),  # left: u
        FormulaTestCase.value(params={"q_pos": 2.0, "q_neg": -0.5}, x=-0.25, c=0.0, expected=-0.5),  # left: -sqrt(-u)
        FormulaTestCase.value(params={"q_pos": 2.0, "q_neg": 0.0}, x=1.0, c=2.0, expected=0.125),  # u = 1 - 2/4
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
            meaning=r"The departure from 1 of the power right of the root, where $\tmp{u}$ is positive.",
        ),
        ParamPresentation(
            "q_neg",
            latex_symbol="q_{-}",
            meaning=r"The departure from 1 of the power left of the root, where $\tmp{u}$ is negative.",
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \frac{\c}{2 + \param{q_pos}}"),)
    expression = r"\splitpower{\tmp{u}}{1 + \param{q_neg}}{1 + \param{q_pos}} + \tinylinearterm{\tmp{u}}"
    interval = "[-1, 1]"
    summary = (
        "A root with a different power on each side, so that each side can be flat, steep or nearly straight on its "
        "own."
    )
    notes = (
        r"Next to the root, a large power of $|\tmp{u}|$ underflows to 0, so the function is "
        r"$\tinylinearterm{\tmp{u}}$ alone there.",
        r"A larger power left of the root gives the mirror image, with $\x$, $f$ and $\c$ negated, so "
        r"$\param{q_neg} < \param{q_pos}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda q_pos: 1.0 / (2.0 + q_pos))
