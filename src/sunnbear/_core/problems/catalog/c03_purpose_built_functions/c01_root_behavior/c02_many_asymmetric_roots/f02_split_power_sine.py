"""This formula is the split power of ``g = sin(0.5*pi*n*x - c)``: a sine whose half-waves take different powers."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.floats import TINY_LINEAR_TERM_SLOPE
from sunnbear._core.utils.math_functions import split_power

from .helpers import is_valid_root_count


class SplitPowerSine(Formula):
    """`SplitPowerSine` is the `split_power` of ``g = sin(0.5*pi*n*x - c)`` plus a tiny linear term, on ``[-1, 1]``.

    The split power is ``g^(1 + q_pos)`` on the positive half-waves and ``-abs(g)^(1 + q_neg)`` on the negative ones.
    ``q_pos`` and ``q_neg`` are the departures of the 2 powers from 1:

    - a positive departure flattens the half-waves of its power next to the roots;
    - a negative departure makes those half-waves steep there, with an infinite slope at each root.

    ``n`` is the number of roots in the interval, an odd whole number of at least 3. ``q_neg`` lies above -1, so that
    both powers are positive, and below ``q_pos``, so that the larger power lies on the positive half-waves.

    The linear term ``TINY_LINEAR_TERM_SLOPE*g`` keeps the function from being exactly 0 next to its roots, where a
    large power of ``abs(g)`` underflows, as `SignedPower1` explains for the same term.

    ``c`` is the phase, so it shifts x by ``2/(pi*n)`` per unit of ``c``.
    """

    number = (3, 1, 2, 2)
    name = "Split power - sine"
    param_names = ("n", "q_pos", "q_neg")

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, q_pos: float, q_neg: float) -> float:
        """Evaluate the split power of ``g = sin(0.5*pi*n*x - c)``, plus the linear term."""
        g = math.sin(0.5 * math.pi * n * x - c)
        return split_power(g, p_neg=1.0 + q_neg, p_pos=1.0 + q_pos) + TINY_LINEAR_TERM_SLOPE * g

    def interval_bounds(self, n: float, q_pos: float, q_neg: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes, 1 flat side and a flat side with a steep side, each at 4 values of ``n``.

        ``n`` takes only the odd integer just above each of 2^1, 2^3, 2^5 and 2^7, because ``n`` changes the core solver
        configs' evaluation counts little. The recipe of 1 flat side starts at ``q_pos = 10^-8``, where the function is
        nearly the plain sine.
        """
        n_axis = ParamAxis("n", 1.0, 7.0, 2.0, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER)
        return (
            ParamProductGrid(
                axes=(
                    n_axis,
                    ParamAxis("q_pos", -8.0, 1.4, 0.2, ParamNotation.POW10),
                    ParamAxis("q_neg", 0.0, 0.0, 1.0),
                ),
                summary=(
                    r"1 flat side: $\param{n}$ = 3, 9, 33 and 129, combined with $\param{q_pos}$ from $10^{-8}$, "
                    r"where the function is nearly the plain sine, to $10^{1.4}$, at $\param{q_neg} = 0$."
                ),
            ),
            ParamProductGrid(
                axes=(
                    n_axis,
                    ParamAxis("q_pos", 0.0, 1.2, 0.4, ParamNotation.POW10),
                    ParamAxis("q_neg", -0.7, -0.1, 0.2, ParamNotation.NEG_POW10),
                ),
                summary=(
                    r"A flat side with a steep side: $\param{n}$ = 3, 9, 33 and 129, combined with $\param{q_pos}$ "
                    r"from 1 to $10^{1.2}$ and with $\param{q_neg}$ from $-10^{-0.7}$ to $-10^{-0.1}$."
                ),
            ),
        )

    def is_param_tuple_valid(self, n: float, q_pos: float, q_neg: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_valid_root_count(n) and -1.0 < q_neg < q_pos

    test_cases = (
        # a positive maximum, where g = 1
        FormulaTestCase.value(params={"n": 3.0, "q_pos": 1.0, "q_neg": 0.0}, x=1.0 / 3.0, c=0.0, expected=1.0),
        # g = sin(pi/6) = 1/2 on a positive half-wave, and -1/2 on a negative one
        FormulaTestCase.value(
            params={"n": 3.0, "q_pos": 1.0, "q_neg": 0.0}, x=1.0 / 9.0, c=0.0, expected=0.25, rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"n": 3.0, "q_pos": 1.0, "q_neg": -0.5}, x=-1.0 / 9.0, c=0.0, expected=-math.sqrt(0.5), rtol=1e-14
        ),
        FormulaTestCase.value(params={"n": 3.0, "q_pos": 1.0, "q_neg": 0.0}, x=0.0, c=0.0, expected=0.0),  # a root
        FormulaTestCase.invalid(params={"n": 1.0, "q_pos": 1.0, "q_neg": 0.0}),
        FormulaTestCase.invalid(params={"n": 4.0, "q_pos": 1.0, "q_neg": 0.0}),
        FormulaTestCase.invalid(params={"n": 3.0, "q_pos": 0.5, "q_neg": 0.5}),  # equal departures: no split
        FormulaTestCase.invalid(params={"n": 3.0, "q_pos": 0.0, "q_neg": -1.0}),  # a power of 0
        FormulaTestCase.interval_bounds(params={"n": 3.0, "q_pos": 1.0, "q_neg": 0.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SplitPowerSinePresentation(FormulaPresentation, formula=SplitPowerSine):
    """This class declares what a reader sees of `SplitPowerSine`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of roots in the interval."),
        ParamPresentation(
            "q_pos",
            latex_symbol="q_{+}",
            meaning=r"The departure from 1 of the power where $\tmp{g}$ is positive.",
        ),
        ParamPresentation(
            "q_neg",
            latex_symbol="q_{-}",
            meaning=r"The departure from 1 of the power where $\tmp{g}$ is negative.",
        ),
    )
    definitions = ((r"\tmp{g}", r"\sin\left(\frac{\pi}{2} \param{n} \x - \c\right)"),)
    expression = r"\splitpower{\tmp{g}}{1 + \param{q_neg}}{1 + \param{q_pos}} + 2^{-918} \, \tmp{g}"
    interval = "[-1, 1]"
    summary = (
        "A sine whose positive and negative half-waves take different powers, so that each root has 2 unlike sides."
    )
    notes = (
        r"The term $2^{-918} \, \tmp{g}$ keeps the function from being exactly 0 next to its roots, where a large "
        r"power of $|\tmp{g}|$ underflows to 0.",
        r"A larger power on the negative half-waves gives the mirror image, with $\x$, $f$ and $\c$ negated, so "
        r"$\param{q_neg} < \param{q_pos}$.",
    )
    param_conditions = (r"$\param{n}$ is an odd integer of at least 3", r"$-1 < \param{q_neg} < \param{q_pos}$")
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda n: 2.0 / (math.pi * n))
