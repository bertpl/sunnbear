"""This formula is the serpentine curve ``u/(1 + u^2)`` of the split power ``u`` of ``g = x - c``."""

import math

from sunnbear._core.problems.catalog.c03_purpose_built_functions.c01_root_behavior.helpers import split_power
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.floats import TINY_LINEAR_TERM_SLOPE

# ``abs(u)`` stays below 10 to this power on the interval, so that ``u^2`` does not overflow: the computed f would be 0
# wherever it does.
_MAX_LOG10_ABS_U = 150.0


class SplitPowerSerpentine(Formula):
    """`SplitPowerSerpentine` is ``u/(1 + u^2)`` on ``[-d, d]``, with ``u`` the `split_power` of ``g = x - c``.

    ``u`` is ``g^(1 + q_pos)`` right of the root and ``-abs(g)^(1 + q_neg)`` left of it, plus a tiny linear term that
    `split_power` explains. As in `SplitPowerLinear`:

    - ``q_pos`` and ``q_neg`` are the departures of the 2 powers from 1: a positive one gives a flat side of the root, a
      negative one a steep side;
    - ``q_neg`` lies above -1, so that both powers are positive, and below ``q_pos``, so that the larger power lies
      right of the root.

    Next to the root, f is nearly ``u``. It has its minimum -1/2 at ``g = -1`` and its maximum 1/2 at ``g = 1``, and
    falls back toward 0 beyond both, the faster the larger the power on that side.

    ``c`` shifts x, so the root lies at ``x = c``.
    """

    number = (3, 1, 1, 3)
    name = "Split-power serpentine"
    param_names = ("q_pos", "q_neg", "d")

    @staticmethod
    def parametrized_fun(x: float, c: float, q_pos: float, q_neg: float, d: float) -> float:
        """Evaluate ``u/(1 + u^2)``, with ``u`` the split power of ``x - c``; ``d`` sets only the interval."""
        u = split_power(x - c, q_pos, q_neg)
        return u / (1.0 + u * u)

    def interval_bounds(self, q_pos: float, q_neg: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-d, d]``."""
        return (-d, d)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the root is flat on its right, and steep, straight or flat on its left.

        - The power right of the root starts at about 3, because smaller powers give easier test problems, of which the
          catalog holds many.
        - ``d`` starts at 1, where the extrema lie on the bounds at ``c = 0``. A larger ``d`` makes f non-monotonic on
          the interval, and spreads its values over more orders of magnitude.
        """
        q_pos_axis = ParamAxis("q_pos", 0.3, 1.4, 0.1, ParamNotation.POW10)
        d_axis = ParamAxis("d", 0.0, 4.0, 0.2, ParamNotation.POW10)
        return (
            ParamSubsetGrid(
                axes=(q_pos_axis, ParamAxis("q_neg", -1.0, -0.1, 0.1, ParamNotation.NEG_POW10), d_axis),
                n_tuples=200,
                summary=(
                    r"Root flat on the right, steep on the left: $\param{q_pos}$ from $10^{0.3}$ to $10^{1.4}$, "
                    r"$\param{q_neg}$ from $-10^{-1}$ to $-10^{-0.1}$, and $\param{d}$ from 1, where the extrema lie "
                    r"on the bounds at $\c = 0$, to $10^4$."
                ),
            ),
            ParamSubsetGrid(
                axes=(q_pos_axis, ParamAxis("q_neg", 0.0, 0.0, 1.0), d_axis),
                n_tuples=50,
                summary=(
                    r"Root flat on the right, straight on the left: $\param{q_pos}$ from $10^{0.3}$ to $10^{1.4}$ and "
                    r"$\param{d}$ from 1 to $10^4$, at $\param{q_neg} = 0$."
                ),
            ),
            ParamSubsetGrid(
                axes=(q_pos_axis, ParamAxis("q_neg", -1.0, 0.2, 0.2, ParamNotation.POW10), d_axis),
                n_tuples=80,
                summary=(
                    r"Root flat on both sides: $\param{q_pos}$ from $10^{0.3}$ to $10^{1.4}$, $\param{q_neg}$ from "
                    r"$10^{-1}$ to $10^{0.2}$, and $\param{d}$ from 1 to $10^4$."
                ),
            ),
        )

    def is_param_tuple_valid(self, q_pos: float, q_neg: float, d: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`.

        While the root lies on the interval, ``abs(g)`` is at most ``2*d``, which bounds ``abs(u)``.
        """
        return -1.0 < q_neg < q_pos and d > 0.0 and (1.0 + q_pos) * math.log10(2.0 * d) <= _MAX_LOG10_ABS_U

    test_cases = (
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0, "d": 4.0}, x=1.0, c=0.0, expected=0.5),  # the maximum
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0, "d": 4.0}, x=-1.0, c=0.0, expected=-0.5),  # minimum
        FormulaTestCase.value(
            params={"q_pos": 1.0, "q_neg": 0.0, "d": 4.0}, x=2.0, c=0.0, expected=4.0 / 17.0, rtol=1e-14
        ),  # right: u = g^2
        FormulaTestCase.value(
            params={"q_pos": 1.0, "q_neg": -0.5, "d": 4.0}, x=-4.0, c=0.0, expected=-0.4, rtol=1e-14
        ),  # left: u = -sqrt(-g)
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0, "d": 4.0}, x=1.5, c=0.5, expected=0.5),  # g = 1
        FormulaTestCase.value(params={"q_pos": 1.0, "q_neg": 0.0, "d": 4.0}, x=0.5, c=0.5, expected=0.0),  # the root
        # 0.5^2001 underflows to 0, so only the linear term is left
        FormulaTestCase.value(
            params={"q_pos": 2000.0, "q_neg": 0.0, "d": 0.5},
            x=0.5,
            c=0.0,
            expected=0.5 * TINY_LINEAR_TERM_SLOPE,
            rtol=1e-12,
            atol=0.0,
        ),
        # far in the tail, f is about 1/u, and not 0
        FormulaTestCase.value(
            params={"q_pos": 29.0, "q_neg": 0.0, "d": 1e4}, x=1e4, c=0.0, expected=1e-120, rtol=1e-12, atol=0.0
        ),
        FormulaTestCase.invalid(params={"q_pos": 0.5, "q_neg": 0.5, "d": 1.0}),  # equal departures: no split
        FormulaTestCase.invalid(params={"q_pos": 0.0, "q_neg": -1.0, "d": 1.0}),  # a power of 0 left of the root
        FormulaTestCase.invalid(params={"q_pos": 1.0, "q_neg": 0.0, "d": 0.0}),  # an empty interval
        FormulaTestCase.invalid(params={"q_pos": 39.0, "q_neg": 0.0, "d": 1e4}),  # abs(u) reaches 20000^40
        FormulaTestCase.interval_bounds(params={"q_pos": 1.0, "q_neg": 0.0, "d": 4.0}, expected=(-4.0, 4.0)),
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
            meaning=r"The departure from 1 of the power right of the root, where $\tmp{g}$ is positive.",
        ),
        ParamPresentation(
            "q_neg",
            latex_symbol="q_{-}",
            meaning=r"The departure from 1 of the power left of the root, where $\tmp{g}$ is negative.",
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The distance from 0 to each bound of the interval."),
    )
    definitions = (
        (r"\tmp{g}", r"\x - \c"),
        (
            r"\tmp{u}",
            r"\begin{cases} "
            r"\tmp{g}^{1 + \param{q_pos}} & \text{if } \tmp{g} > 0 \\ "
            r"-|\tmp{g}|^{1 + \param{q_neg}} & \text{otherwise} "
            r"\end{cases} + 2^{-918} \, \tmp{g}",
        ),
    )
    expression = r"\frac{\tmp{u}}{1 + \tmp{u}^2}"
    interval = r"[-\param{d}, \param{d}]"
    summary = (
        "A root with a different power on each side, between a minimum and a maximum, beyond which the function falls "
        "back toward 0."
    )
    notes = (
        r"As a function of $\tmp{u}$, the expression is the serpentine curve, which Newton named. $f$ has its "
        r"minimum $-\frac{1}{2}$ at $\tmp{g} = -1$ and its maximum $\frac{1}{2}$ at $\tmp{g} = 1$, whatever the 2 "
        r"powers.",
        r"The term $2^{-918} \, \tmp{g}$ keeps the function from being exactly 0 next to its root, where a large "
        r"power of $|\tmp{g}|$ underflows to 0.",
        r"A larger power left of the root gives the mirror image, with $\x$, $f$ and $\c$ negated, so "
        r"$\param{q_neg} < \param{q_pos}$.",
    )
    param_conditions = (
        r"$-1 < \param{q_neg} < \param{q_pos}$",
        r"$\param{d} > 0$",
        r"$(2 \, \param{d})^{1 + \param{q_pos}} \le 10^{150}$, so that $\tmp{u}^2$ stays finite on the interval",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
