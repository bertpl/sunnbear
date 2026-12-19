"""This formula raises ``u = x - c`` to a power that grows as x approaches the root, and keeps the sign of ``u``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE, split_power, tiny_linear_term

# With `w` and `d` at most at these values, ``abs(f)`` stays below 10^13 on the interval, because ``abs(u)`` is below 2
# there.
_HIGHEST_W = 100.0
_HIGHEST_D = 1.0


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
    param_names = ("w", "d", "alpha")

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
        """Return 5 recipes of growth of the power: weak, strong, near the root, moderate, and strong at a small ``w``.

        - The first recipe starts near the smallest ``w`` at which candidate validation does not reject the function as
          linear. It keeps ``d`` at 1, because at a tiny ``w``, a smaller ``d`` makes the function linear.
        - The third recipe holds the hardest test problems: the closer to the root the power starts to grow, the harder
          the test problem, until ``d`` reaches about 10^-8. Below that, the test problems get easier again.
        - The fourth and the fifth recipe add test problems of medium difficulty: the fourth adds tuples in the first
          recipe's range of ``w`` from 10^-5 to 10^-2, and the fifth adds tuples in the second recipe's range of ``w``
          from 10^-2 to 10^-1.
        - ``alpha`` starts above 0, because at 0 the function is a straight line left of the root, and then only 1 side
          of the root is flat.
        """
        alpha_axis = ParamAxis("alpha", 0.1, 1.0, 0.1)
        return (
            ParamSubsetGrid(
                axes=(ParamAxis("w", -10.0, -2.0, 0.1, ParamNotation.POW10), ParamAxis("d", 1.0, 1.0, 1.0), alpha_axis),
                n_tuples=150,
                summary=(
                    r"Weak growth, from almost a straight line to a slightly flat root: $\param{w}$ from $10^{-10}$ to "
                    r"$10^{-2}$ and $\param{alpha}$ from 0.1 to 1, at $\param{d} = 1$."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("w", -2.0, 1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d", -8.0, 0.0, 0.2, ParamNotation.POW10),
                    alpha_axis,
                ),
                n_tuples=300,
                summary=(
                    r"Strong growth, starting far from the root or close to it: $\param{w}$ from $10^{-2}$ to 10, "
                    r"$\param{d}$ from $10^{-8}$ to 1, and $\param{alpha}$ from 0.1 to 1."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("w", -1.0, 1.0, 0.1, ParamNotation.POW2),
                    ParamAxis("d", -8.0, -3.0, 0.2, ParamNotation.POW10),
                    ParamAxis("alpha", 0.2, 1.0, 0.1),
                ),
                n_tuples=150,
                summary=(
                    r"Growth close to the root: $\param{w}$ from $2^{-1}$ to 2, $\param{d}$ from $10^{-8}$ to "
                    r"$10^{-3}$, and $\param{alpha}$ from 0.2 to 1. These values give the hardest test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("w", -5.0, -2.0, 0.1, ParamNotation.POW10), ParamAxis("d", 1.0, 1.0, 1.0), alpha_axis),
                n_tuples=50,
                summary=(
                    r"Moderate growth: $\param{w}$ from $10^{-5}$ to $10^{-2}$ and $\param{alpha}$ from 0.1 to 1, at "
                    r"$\param{d} = 1$."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("w", -2.0, -1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d", -8.0, 0.0, 0.2, ParamNotation.POW10),
                    alpha_axis,
                ),
                n_tuples=100,
                summary=(
                    r"Strong growth at a small $\param{w}$: $\param{w}$ from $10^{-2}$ to $10^{-1}$, $\param{d}$ from "
                    r"$10^{-8}$ to 1, and $\param{alpha}$ from 0.1 to 1."
                ),
            ),
        )

    def is_param_tuple_valid(self, w: float, d: float, alpha: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return 0.0 < w <= _HIGHEST_W and 0.0 < d <= _HIGHEST_D and 0.0 < alpha <= 1.0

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
        FormulaTestCase.invalid(params={"w": 200.0, "d": 1.0, "alpha": 1.0}),
        FormulaTestCase.invalid(params={"w": 1.0, "d": 0.0, "alpha": 1.0}),  # a straight line
        FormulaTestCase.invalid(params={"w": 1.0, "d": 2.0, "alpha": 1.0}),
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
    param_conditions = (
        r"$0 < \param{w} \le 100$ and $0 < \param{d} \le 1$, so that $f$ stays far from overflow",
        r"$0 < \param{alpha} \le 1$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
