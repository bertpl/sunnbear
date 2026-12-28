"""This formula is the serpentine curve ``t/(1 + t^2)``, with ``t`` the split power of ``u = x - c``.

The split power raises the 2 sides of the root to different powers in a sign-preserving way. A tiny linear term is added
to the split power.
"""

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
from sunnbear._core.utils.math_functions import (
    HIGHEST_N_DECADES_OF_FUNCTION_VALUES,
    TINY_LINEAR_TERM_SLOPE,
    split_power,
    tiny_linear_term,
)

# ``abs(t)`` is at most 10 to this power on the interval, so that ``t^2`` does not overflow. Where ``t^2`` overflows to
# infinity, the computed f is exactly 0. The limit is half of `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`, as a limit
# for the size of a value, because ``t`` is squared.
_MAX_LOG10_ABS_T = HIGHEST_N_DECADES_OF_FUNCTION_VALUES / 2.0


class SplitPowerSerpentineParamConditions(ParamConditionsEnum):
    """`SplitPowerSerpentineParamConditions` holds the conditions on the parameters of `SplitPowerSerpentine`."""

    Q_NEG_LIES_BETWEEN_MINUS_1_AND_Q_POS = r"$-1 < \param{q_neg} < \param{q_pos}$"
    B_IS_POSITIVE = r"$\param{b} > 0$"
    SQUARE_OF_T_IS_FINITE = (
        r"$(2 \, \param{b})^{1 + \param{q_pos}} \le 10^{150}$, so that $\tmp{t}^2$ stays finite on the interval"
    )


class SplitPowerSerpentine(Formula):
    """`SplitPowerSerpentine` is ``t/(1 + t^2)`` on ``[-b, b]``, with ``t`` the `split_power` of ``u = x - c``.

    ``t`` is ``u^(1 + q_pos)`` right of the root and ``-abs(u)^(1 + q_neg)`` left of it, plus the linear term
    ``TINY_LINEAR_TERM_SLOPE*u``. The term keeps f from being exactly 0 next to the root, as `SignedPower1` explains for
    the same term. As in `SplitPowerLinear`:

    - ``q_pos`` and ``q_neg`` are the departures of the 2 powers from 1: a positive departure gives a flat side of
      the root, and a negative departure gives a steep side;
    - ``q_neg`` lies above -1, so that both powers are positive, and below ``q_pos``, so that the larger power lies
      right of the root.

    Next to the root, f is nearly ``t``. The function has its minimum -1/2 at ``u = -1`` and its maximum 1/2 at
    ``u = 1``. Beyond each extremum, f returns toward 0, and it does so faster when the power on that side of the
    root is larger.

    ``c`` shifts x, so the root lies at ``x = c``.
    """

    number = (3, 1, 1, 2)
    name = "Split-power serpentine"
    stable_id = "qk1p315f"
    param_names = ("q_pos", "q_neg", "b")
    param_conditions = (SplitPowerSerpentineParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, q_pos: float, q_neg: float, b: float) -> float:
        """Evaluate ``t/(1 + t^2)``, with ``t`` the split power of ``x - c`` plus the linear term.

        ``b`` sets only the interval.
        """
        u = x - c
        t = split_power(u, p_neg=1.0 + q_neg, p_pos=1.0 + q_pos) + tiny_linear_term(u)
        return t / (1.0 + t * t)

    def interval_bounds(self, q_pos: float, q_neg: float, b: float) -> tuple[float, float]:
        """Return the interval ``[-b, b]``."""
        return (-b, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the root is flat on its right, and steep, straight or flat on its left.

        - The power right of the root starts at about 3, well above the power 1 of a straight line, because smaller
          powers give easier test problems, of which the catalog holds many.
        - ``b`` starts at 1, where for ``c = 0`` the extrema lie on the interval's bounds. A larger ``b`` makes f
          non-monotonic on the interval, and spreads its values over more orders of magnitude.
        """
        q_pos_axis = ParamAxis("q_pos", 0.3, 1.4, 0.1, ParamNotation.POW10)
        b_axis = ParamAxis("b", 0.0, 4.0, 0.2, ParamNotation.POW10)
        remark = "The difficulty rises with the flatness of the right side, and then levels off."
        return (
            ParamSubsetGrid(
                axes=(q_pos_axis, ParamAxis("q_neg", -1.0, -0.1, 0.1, ParamNotation.NEG_POW10), b_axis),
                n_tuples=200,
                summary=f"A root that is steep on its left and flat to very flat on its right. {remark}",
            ),
            ParamSubsetGrid(
                axes=(q_pos_axis, ParamAxis("q_neg", 0.0, 0.0, 1.0), b_axis),
                n_tuples=50,
                summary=f"A root that is straight on its left and flat to very flat on its right. {remark}",
            ),
            ParamSubsetGrid(
                axes=(q_pos_axis, ParamAxis("q_neg", -1.0, 0.2, 0.2, ParamNotation.POW10), b_axis),
                n_tuples=80,
                summary=f"A root that is flat on both sides, more so on its right. {remark}",
            ),
        )

    def check_param_tuple_validity(self, q_pos: float, q_neg: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SplitPowerSerpentineParamConditions
        if not -1.0 < q_neg < q_pos:
            return ParamTupleValidity.new_invalid(conditions.Q_NEG_LIES_BETWEEN_MINUS_1_AND_Q_POS)
        elif not b > 0.0:
            return ParamTupleValidity.new_invalid(conditions.B_IS_POSITIVE)

        # While the root lies on the interval, ``abs(u)`` is at most ``2*b``, and ``1 + q_pos`` is the larger of the 2
        # powers, so the condition below bounds ``abs(t)`` on both sides of the root.
        if not (1.0 + q_pos) * math.log10(2.0 * b) <= _MAX_LOG10_ABS_T:
            return ParamTupleValidity.new_invalid(conditions.SQUARE_OF_T_IS_FINITE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0, "b": 4.0}, x=1.0, c=0.0, expected=0.5),  # the maximum
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0, "b": 4.0}, x=-1.0, c=0.0, expected=-0.5),  # minimum
        FormulaTestCase.value(
            params={"q_pos": 1.0, "q_neg": 0.0, "b": 4.0}, x=2.0, c=0.0, expected=4.0 / 17.0, rtol=1e-14
        ),  # right: t = u^2
        FormulaTestCase.value(
            params={"q_pos": 1.0, "q_neg": -0.5, "b": 4.0}, x=-4.0, c=0.0, expected=-0.4, rtol=1e-14
        ),  # left: t = -sqrt(-u)
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0, "b": 4.0}, x=1.5, c=0.5, expected=0.5),  # u = 1
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0, "b": 4.0}, x=0.5, c=0.5, expected=0.0),  # the root
        # 0.5^2001 underflows to 0, so only the linear term is left
        FormulaTestCase.value(
            params={"q_pos": 2000.0, "q_neg": 0.0, "b": 0.5},
            x=0.5,
            c=0.0,
            expected=0.5 * TINY_LINEAR_TERM_SLOPE,
            rtol=1e-12,
            atol=0.0,
        ),
        # far in the tail, f is about 1/t, and not 0
        FormulaTestCase.value(
            params={"q_pos": 29.0, "q_neg": 0.0, "b": 1e4}, x=1e4, c=0.0, expected=1e-120, rtol=1e-12, atol=0.0
        ),
        FormulaTestCase.invalid(params={"q_pos": 0.5, "q_neg": 0.5, "b": 1.0}),  # equal departures: no split
        FormulaTestCase.invalid(params={"q_pos": 0.0, "q_neg": -1.0, "b": 1.0}),  # a power of 0 left of the root
        FormulaTestCase.invalid(params={"q_pos": 1.0, "q_neg": 0.0, "b": 0.0}),  # an empty interval
        FormulaTestCase.invalid(params={"q_pos": 39.0, "q_neg": 0.0, "b": 1e4}),  # abs(t) reaches 20000^40
        FormulaTestCase.interval_bounds(params={"q_pos": 1.0, "q_neg": 0.0, "b": 4.0}, expected=(-4.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SplitPowerSerpentinePresentation(FormulaPresentation, formula=SplitPowerSerpentine):
    """This class declares what a reader sees of `SplitPowerSerpentine`."""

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
        ParamPresentation("b", latex_symbol="b", meaning="The distance from 0 to each bound of the interval."),
    )
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{t}", r"\splitpower{\tmp{u}}{1 + \param{q_neg}}{1 + \param{q_pos}} + \tinylinearterm{\tmp{u}}"),
    )
    expression = r"\frac{\tmp{t}}{1 + \tmp{t}^2}"
    interval = r"[-\param{b}, \param{b}]"
    summary = (
        "A root with a different power on each side, between a minimum and a maximum, beyond which the function "
        "returns toward 0."
    )
    notes = (
        r"As a function of $\tmp{t}$, the expression is the serpentine curve, which Newton named. $f$ has its "
        r"minimum $-\frac{1}{2}$ at $\tmp{u} = -1$ and its maximum $\frac{1}{2}$ at $\tmp{u} = 1$, whatever the 2 "
        r"powers.",
        r"Next to the root, a large power of $|\tmp{u}|$ underflows to 0, so $\tmp{t}$ is $\tinylinearterm{\tmp{u}}$ "
        "alone there.",
        r"A larger power left of the root gives the mirror image, with $\x$, $f$ and $\c$ negated, so "
        r"$\param{q_neg} < \param{q_pos}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
