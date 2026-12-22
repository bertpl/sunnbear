"""This formula is the self-power function ``y^y``, minus its value 1 at ``y = 1``, where the root lies."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX

# ``y^y`` overflows float64 above about y = 143.02. At the upper bound y is ``1 + d2`` at ``c = 0``, and a
# negative c raises it by at most ``d1``, because the range of c keeps the root inside the interval. ``d1`` is below 1,
# so `_HIGHEST_D2` keeps y below 143.02.
_HIGHEST_D2 = 141.0


class SelfPowerFunction(Formula):
    """`SelfPowerFunction` is ``y^y - 1`` on ``[-d1, d2]``, with ``y = 1 + x`` at ``c = 0``.

    ``y^y`` is defined for ``y > 0``, and it:

    - falls from 1 at ``y = 0`` to its minimum, about 0.69 at ``y = 1/e``;
    - returns to 1 at ``y = 1``, the root of f;
    - then grows faster than an exponential.

    At ``c = 0`` the root lies at ``x = 0``, and ``d1`` and ``d2`` are its distances to the lower and the upper bound.

    ``c`` moves the root to ``x = s``, with ``s = (d1 + d2)*c``, in units of the interval's width ``d1 + d2``:

    - for ``c <= 0`` it shifts x;
    - for ``c > 0`` a shift would move the end ``y = 0`` of the domain toward the lower bound, or past it, so x is
      stretched about that end, which stays at ``x = -1``.
    """

    number = (3, 2, 1, 3)
    name = "Self-power function"
    stable_id = "w55qs2p7"
    param_names = ("d1", "d2")

    @staticmethod
    def parametrized_fun(x: float, c: float, d1: float, d2: float) -> float:
        """Evaluate ``y^y - 1`` as ``expm1((1 + u)*log1p(u))``, with ``u = y - 1``.

        This form keeps full precision next to the root.
        """
        s = (d1 + d2) * c
        if c > 0.0:
            u = (x - s) / (1.0 + s)
        else:
            u = x - s
        return math.expm1((1.0 + u) * math.log1p(u))

    def interval_bounds(self, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-d1, d2]``."""
        return (-d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 for a narrow interval, 1 for strong growth, and 1 for a root close to the lower bound.

        The recipe of strong growth sweeps ``d1`` up to 0.95, so that some intervals also hold the minimum of
        ``y^y``, at ``x = 1/e - 1``, and f is not monotonic there.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d1", -10.0, -7.0, 0.05, ParamNotation.POW10),
                    ParamAxis("d2", -10.0, -7.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=120,
                summary=r"Almost a straight line: $\param{d1}$ and $\param{d2}$ from $10^{-10}$ to $10^{-7}$.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d1", -7.0, -1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d2", -7.0, -1.0, 0.1, ParamNotation.POW10),
                ),
                n_tuples=80,
                summary=r"Slightly curved: $\param{d1}$ and $\param{d2}$ from $10^{-7}$ to $10^{-1}$.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d1", 0.05, 0.95, 0.05),
                    ParamAxis("d2", -1.0, 2.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=150,
                summary=(
                    r"Moderate to strong growth: $\param{d1}$ from 0.05 to 0.95, where values above 0.63 put the "
                    r"function's minimum inside the interval, and $\param{d2}$ from $10^{-1}$ to $10^2$, the "
                    r"last power of 10 before $f$ overflows."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d1", -5.0, -1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d2", 0.0, 2.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=100,
                summary=(
                    r"Root close to the lower bound: $\param{d1}$ from $10^{-5}$ to $10^{-1}$, and $\param{d2}$ from 1 "
                    r"to $10^2$."
                ),
            ),
        )

    def is_param_tuple_valid(self, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return 0.0 < d1 < 1.0 and 0.0 < d2 <= _HIGHEST_D2

    test_cases = (
        FormulaTestCase.value(params={"d1": 0.5, "d2": 1.5}, x=0.0, c=0.0, expected=0.0),  # the root
        # c = 1/4 and c = -1/8 move the root by these fractions of the interval's width 2
        FormulaTestCase.value(params={"d1": 0.5, "d2": 1.5}, x=0.5, c=0.25, expected=0.0),
        FormulaTestCase.value(params={"d1": 0.5, "d2": 1.5}, x=-0.25, c=-0.125, expected=0.0),
        FormulaTestCase.value(params={"d1": 0.5, "d2": 2.0}, x=2.0, c=0.0, expected=26.0, rtol=1e-14),  # 3^3 - 1
        FormulaTestCase.value(
            params={"d1": 0.5, "d2": 2.0}, x=-0.5, c=0.0, expected=math.sqrt(0.5) - 1.0, rtol=1e-14
        ),  # y = 1/2
        # at c = 1/2 the root is s = 1, and x = 3 is stretched to y = (1 + 3)/(1 + s) = 2
        FormulaTestCase.value(params={"d1": 0.5, "d2": 1.5}, x=3.0, c=0.5, expected=3.0, rtol=1e-14),
        # at c = -1/8 the root is s = -1/4, and x = 3/4 is shifted to y = 1 + x - s = 2
        FormulaTestCase.value(params={"d1": 0.5, "d2": 1.5}, x=0.75, c=-0.125, expected=3.0, rtol=1e-14),
        FormulaTestCase.invalid(params={"d1": 0.0, "d2": 1.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"d1": 1.0, "d2": 1.0}),  # the end of the domain on the lower bound
        FormulaTestCase.invalid(params={"d1": 0.5, "d2": 0.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"d1": 0.5, "d2": 150.0}),  # f overflows at the upper bound
        FormulaTestCase.interval_bounds(params={"d1": 0.5, "d2": 10.0}, expected=(-0.5, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SelfPowerFunctionPresentation(FormulaPresentation, formula=SelfPowerFunction):
    """This class declares what a reader sees of `SelfPowerFunction`."""

    param_presentations = (
        ParamPresentation(
            "d1", latex_symbol="d_1", meaning=r"The distance from the root to the lower bound at $\c = 0$."
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning=r"The distance from the root to the upper bound at $\c = 0$."
        ),
    )
    definitions = (
        (r"\tmp{s}", r"(\param{d1} + \param{d2}) \, \c"),
        (
            r"\tmp{u}",
            r"\begin{cases} \frac{\x - \tmp{s}}{1 + \tmp{s}} & \text{for}\: \c > 0 \\ "
            r"\x - \tmp{s} & \text{for}\: \c \le 0 \end{cases}",
        ),
    )
    expression = r"(1 + \tmp{u})^{1 + \tmp{u}} - 1"
    interval = r"[-\param{d1}, \param{d2}]"
    summary = (
        r"The function $\x^{\x}$, moved so that its value 1 at $\x = 1$ becomes the root. On a narrow interval it is "
        "nearly a straight line, and on a wide one it grows over many orders of magnitude, faster than an exponential."
    )
    notes = (
        r"$\c$ moves the root to $\x = \tmp{s}$, in units of the interval's width $\param{d1} + \param{d2}$.",
        r"The function is defined only for $\tmp{u} > -1$. Where a shift by $\tmp{s}$ would move the end "
        r"$\tmp{u} = -1$ of its domain toward the lower bound of the interval, $\x$ is stretched "
        r"about that end instead, so that the end stays at $\x = -1$.",
        r"The formula computes $f$ as $$\exp\left((1 + \tmp{u}) \ln(1 + \tmp{u})\right) - 1,$$ with $\exp(\cdot) - 1$ "
        r"and $\ln(1 + \tmp{u})$ each computed by a single function, so that $f$ keeps full precision next to its "
        r"root.",
        r"$f$ has its minimum at $\tmp{u} = 1/e - 1$. Left of it, $f$ rises back toward 0, which it reaches only at "
        r"the end of its domain, so $f$ has 1 root.",
    )
    param_conditions = (
        r"$0 < \param{d1} < 1$, so that the interval lies inside the function's domain",
        r"$0 < \param{d2} \le 141$, so that $f$ stays finite at every $\c$",
    )
    effect_of_c = ShiftsOrStretchesX()
