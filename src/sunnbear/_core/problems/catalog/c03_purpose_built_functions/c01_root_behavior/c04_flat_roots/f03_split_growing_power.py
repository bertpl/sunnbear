"""This formula raises ``u = x - c`` to a power that grows as x approaches the root, and keeps the sign of ``u``."""

import math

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


class SplitGrowingPowerParamConditions(ParamConditionsEnum):
    """`SplitGrowingPowerParamConditions` holds the conditions on the parameters of `SplitGrowingPower`."""

    W_AND_D_ARE_POSITIVE = r"$\param{w} > 0$ and $\param{d} > 0$"
    ALPHA_IS_IN_RANGE = r"$0 < \param{alpha} \le 1$"


class SplitGrowingPower(Formula):
    """`SplitGrowingPower` is the `split_power` of ``u = x - c`` with growing powers, plus a tiny linear term.

    The interval is ``[-1, 1]``. With ``v = ln(1 + d/abs(u))``, the power of ``abs(u)`` is ``1 + w*v`` right of the root
    and ``1 + alpha*w*v`` left of it:

    - far from the root, where ``abs(u)`` is much larger than ``d``, ``v`` is nearly 0, so the function is nearly the
      line ``u``;
    - closer to the root than about ``d``, the power grows as ``-w*ln(abs(u))``, without a limit, so the root is flatter
      than the root of any fixed power of ``u``.

    The parameters set where and how fast the power grows:

    - ``w`` is how fast the power grows right of the root;
    - ``d`` is the distance from the root within which the power grows;
    - ``alpha`` is how fast the power grows left of the root, as a share of ``w``. A value above 1 gives the mirror
      image, with x, f and ``c`` negated, of the test problem with ``1/alpha`` in place of ``alpha`` and ``alpha*w`` in
      place of ``w``, so the formula allows only ``alpha <= 1``.

    ``c`` shifts x, so the root lies at ``x = c``.

    The linear term keeps the function from being exactly 0 next to its root, where a large power of ``abs(u)``
    underflows, as `SignedPower1` explains for the same term.
    """

    number = (3, 1, 4, 3)
    name = "Split growing power"
    stable_id = "i6js5fn1"
    param_names = ("w", "d", "alpha")
    param_conditions = (SplitGrowingPowerParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, w: float, d: float, alpha: float) -> float:
        """Evaluate the split power of ``x - c`` plus the linear term, or 0 at the root, where ``v`` is undefined."""
        u = x - c
        if u == 0.0:
            return 0.0
        else:
            v = math.log1p(d / abs(u))
            return split_power(u, p_neg=1.0 + alpha * w * v, p_pos=1.0 + w * v) + tiny_linear_term(u)

    def interval_bounds(self, w: float, d: float, alpha: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 2 of a slowly growing power, 2 of a fast-growing one, and 1 of growth only near the root.

        - The 2 recipes of a slowly growing power keep ``d`` at 1, because at a tiny ``w``, a smaller ``d`` makes the
          function linear.

          - The one with the wider range of ``w`` starts near the smallest ``w`` at which candidate validation does not
            reject the function as linear.
          - The one with the narrower range adds test problems of low to medium difficulty, at the largest ``w`` of the
            wider range.

        - Of the 2 recipes of a fast-growing power, the one with the narrower range of ``w`` adds test problems between
          the easiest and the hardest, at the smallest ``w`` of the wider range.
        - The recipe of growth only near the root holds the hardest test problems. ``d`` stops at 10^-8, because the
          test problems get easier again at the smallest ``d``.
        - ``alpha`` starts above 0, because at 0 the function is a straight line left of the root, and then only 1 side
          of the root is flat.
        """
        alpha_axis = ParamAxis("alpha", 0.1, 1.0, 0.1)
        return (
            ParamProductGrid(
                axes=(ParamAxis("w", -10.0, -2.0, 0.1, ParamNotation.POW10), ParamAxis("d", 1.0, 1.0, 1.0), alpha_axis),
                n_tuples=150,
                summary=(
                    "Almost exactly a straight line, up to a slightly flat root. The flatter the root, the harder the "
                    "test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("w", -2.0, 1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d", -8.0, 0.0, 0.2, ParamNotation.POW10),
                    alpha_axis,
                ),
                n_tuples=300,
                summary=(
                    "A slightly to extremely flat root, with a function that flattens over the whole interval or only "
                    "close to that root. The hardest test problems lie between the least and the most flat roots."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("w", -1.0, 1.0, 0.1, ParamNotation.POW2),
                    ParamAxis("d", -8.0, -3.0, 0.2, ParamNotation.POW10),
                    ParamAxis("alpha", 0.2, 1.0, 0.1),
                ),
                n_tuples=150,
                summary=(
                    "The function looks like a straight line, and flattens strongly only very close to its root. This "
                    "gives the hardest test problems of this formula."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("w", -5.0, -2.0, 0.1, ParamNotation.POW10), ParamAxis("d", 1.0, 1.0, 1.0), alpha_axis),
                n_tuples=50,
                summary="A barely to slightly flat root, which adds test problems of low to medium difficulty.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("w", -2.0, -1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d", -8.0, 0.0, 0.2, ParamNotation.POW10),
                    alpha_axis,
                ),
                n_tuples=100,
                summary=(
                    "A slightly to moderately flat root, which adds test problems between the easiest and the hardest "
                    "ones of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, w: float, d: float, alpha: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SplitGrowingPowerParamConditions
        if not (w > 0.0 and d > 0.0):
            return ParamTupleValidity.new_invalid(conditions.W_AND_D_ARE_POSITIVE)
        elif not 0.0 < alpha <= 1.0:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at abs(u) = 1/2 and d = 1, v is ln(3)
        FormulaTestCase.value(
            params={"w": 2.0, "d": 1.0, "alpha": 0.5},
            x=0.5,
            c=0.0,
            expected=0.5 ** (1.0 + 2.0 * math.log(3.0)),
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"w": 2.0, "d": 1.0, "alpha": 0.5},
            x=-0.5,
            c=0.0,
            expected=-(0.5 ** (1.0 + math.log(3.0))),
            rtol=1e-14,
        ),
        # at abs(u) = 1, every power is 1
        FormulaTestCase.value(params={"w": 2.0, "d": 1.0, "alpha": 0.5}, x=1.0, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"w": 2.0, "d": 1.0, "alpha": 0.5}, x=-1.0, c=0.0, expected=-1.0),
        FormulaTestCase.value(params={"w": 2.0, "d": 1.0, "alpha": 0.5}, x=0.25, c=0.25, expected=0.0),  # x is the root
        FormulaTestCase.value(  # c moves the root
            params={"w": 2.0, "d": 1.0, "alpha": 0.5},
            x=0.75,
            c=0.25,
            expected=0.5 ** (1.0 + 2.0 * math.log(3.0)),
            rtol=1e-14,
        ),
        # the power of abs(u) underflows to 0, so only the linear term is left
        FormulaTestCase.value(
            params={"w": 10.0, "d": 1.0, "alpha": 1.0},
            x=2.0**-30,
            c=0.0,
            expected=2.0**-30 * TINY_LINEAR_TERM_SLOPE,
            rtol=1e-12,
            atol=0.0,
        ),
        FormulaTestCase.invalid(params={"w": 0.0, "d": 1.0, "alpha": 1.0}),  # a straight line
        FormulaTestCase.invalid(params={"w": 1.0, "d": 0.0, "alpha": 1.0}),  # a straight line
        FormulaTestCase.invalid(params={"w": 1.0, "d": 1.0, "alpha": 0.0}),  # straight left of the root
        FormulaTestCase.invalid(params={"w": 1.0, "d": 1.0, "alpha": 1.5}),  # a mirror image
        FormulaTestCase.interval_bounds(params={"w": 1.0, "d": 1.0, "alpha": 1.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SplitGrowingPowerPresentation(FormulaPresentation, formula=SplitGrowingPower):
    """This class declares what a reader sees of `SplitGrowingPower`."""

    param_presentations = (
        ParamPresentation(
            "w", latex_symbol="w", meaning=r"How fast the power grows right of the root, where $\tmp{u}$ is positive."
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The distance from the root within which the power grows."),
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=r"How fast the power grows left of the root, as a share of $\param{w}$.",
        ),
    )
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{v}", r"\ln\left(1 + \frac{\param{d}}{|\tmp{u}|}\right)"),
    )
    expression = (
        r"\splitpower{\tmp{u}}{1 + \param{alpha} \param{w} \tmp{v}}{1 + \param{w} \tmp{v}} + \tinylinearterm{\tmp{u}}"
    )
    interval = "[-1, 1]"
    summary = (
        "A power whose exponent is close to 1 far from the root and grows without limit toward it: nearly a straight "
        "line that flattens out around its root. The exponent can grow at a different rate on each side."
    )
    notes = (
        r"Far from the root, where $|\tmp{u}|$ is much larger than $\param{d}$, $\tmp{v}$ is nearly 0. Next to the "
        r"root, $\tmp{v}$ grows as $-\ln(|\tmp{u}|)$, so the root is flatter than the root of any fixed power of "
        r"$\tmp{u}$.",
        'The formula "Non-analytic smooth function" has a flat root of the same kind, but there the power grows faster '
        "toward the root than a logarithm does.",
        r"Next to the root, a large power of $|\tmp{u}|$ underflows to 0, so the function is "
        r"$\tinylinearterm{\tmp{u}}$ alone there.",
        r"A value of $\param{alpha}$ above 1 would give the mirror image, with $\x$, $f$ and $\c$ negated, of the test "
        r"problem with $1 / \param{alpha}$ in place of $\param{alpha}$ and $\param{alpha} \param{w}$ in place of "
        r"$\param{w}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
