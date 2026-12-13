"""This formula is a smooth function whose derivatives of every order are 0 at its root, so it is not analytic there."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.floats import TINY_LINEAR_TERM_SLOPE


class NonAnalyticSmoothFunction(Formula):
    """`NonAnalyticSmoothFunction` is ``u*exp(-abs(u)^(-p)) - d + eps*u`` with ``u = x - c``, on ``[-1, 1]``.

    At ``u = 0``, f is ``-d``. The function ``h(u) = u*exp(-abs(u)^(-p))`` is smooth, and every derivative of it is 0 at
    ``u = 0``, so its Taylor series there is 0 although ``h`` is not: ``h`` is smooth but not analytic at its root. At
    ``p = 2, d = 0, eps = 0``, f is Cauchy's flat function in the odd form ``x*exp(-x^-2)``.

    At the bounds, ``abs(u)^(-p)`` is 1 for every ``p``, so ``h(-1) = -exp(-1)`` and ``h(1) = exp(-1)``.

    - ``p`` is positive: the power in the exponent. A larger ``p`` makes ``h`` flatter next to 0 and steeper beyond.
    - ``d`` is the level, at least 0 and below ``exp(-1)``, so that f is positive at the upper bound at ``c = 0`` and
      the root lies inside the interval.
    - ``eps`` is 0 or `TINY_LINEAR_TERM_SLOPE`, the slope of the tiny linear term.

    ``c`` shifts x by ``c`` itself.

    In float64, ``exp(-abs(u)^(-p))`` is exactly 0 for ``abs(u)`` below about ``745^(-1/p)``, 0.037 at ``p = 2``, so
    without a level or the tiny linear term f would be exactly 0 on that band around its root. Each recipe avoids that
    band of exact zeros in 1 of 2 ways, as the category's rule for exact zeros of f says:

    - **a level without the slope:** at ``eps = 0``, a level ``d > 0`` moves the root out of the band, on which f is
      exactly ``-d``;
    - **the slope without a level:** at ``d = 0``, f is ``eps*u`` on the band, so its sign changes exactly at the
      root 0, and f is exactly 0 only within about 5e-48 of it, where the term underflows too. The term is anchored at
      that root.
    """

    number = (2, 8, 10)
    name = "Non-analytic smooth function"
    param_names = ("p", "d", "eps")

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, d: float, eps: float) -> float:
        """Evaluate ``u*exp(-abs(u)^(-p)) - d + eps*u`` at ``u = x - c``."""
        u = x - c
        abs_u = abs(u)
        if abs_u == 0.0:
            return -d
        # exp(-t) is exactly 0 in float64 for t above about 745.13, so on the band where abs(u)^(-p) exceeds 746, f is
        # -d + eps*u; the comparison uses abs(u)^p, because abs(u)^(-p) overflows next to u = 0, and plain Python,
        # unlike numba-compiled code, raises on that overflow
        elif abs_u**p < 1.0 / 746.0:
            return -d + eps * u
        else:
            return u * math.exp(-(abs_u ** (-p))) - d + eps * u

    def interval_bounds(self, p: float, d: float, eps: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a sweep of ``p``, a sweep of ``d``, and a spread subset of the pairs of ``p`` and ``d``.

        - The sweep of ``p``: from 2^-8 to 2^3, by factors of 2^0.1, at ``d = 0`` and ``eps = TINY_LINEAR_TERM_SLOPE``,
          the slope without a level. At 2^-8, ``abs(u)^(-p)`` lies between 1 and about 1.1 for every ``abs(u)`` of at
          least 2^-39, the width that bisection's 40 halvings of the interval resolve, so f is close to the line
          ``u*exp(-1)``. At 2^3, the band where ``exp(-abs(u)^(-p))`` underflows reaches 0.44 on each side of the root,
          close to half the interval.
        - The sweep of ``d``: from 2^-128 to 2^-1.5, by factors of 2^1.1, at ``p = 2``, the power of Cauchy's flat
          function, and ``eps = 0``. Below about 2^-120, at each ``p``, the core solver configs spend about as many
          evaluations at every ``d``. The sweep ends at 2^-1.5, the largest level of its grid below ``exp(-1)``. The
          factor 2^1.1 divides the range of ``log2(d)`` evenly, so that the sweep keeps both ends.
        - The subset: 1000 pairs of ``p`` on the axis of its sweep and ``d`` from 2^-128 to 2^-1.5 by factors of 2^0.5,
          at ``eps = 0``, so that the subset holds a level at every power.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("p", -8.0, 3.0, 0.1, ParamNotation.POW2),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("eps", -918.0, -918.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    r"The sweep of $\param{p}$ from $2^{-8}$ to 8 at $\param{d} = 0$, with the slope "
                    r"$\param{eps} = 2^{-918}$: the slope without a level."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("p", 2.0, 2.0, 1.0),
                    ParamAxis("d", -128.0, -1.5, 1.1, ParamNotation.POW2),
                    ParamAxis("eps", 0.0, 0.0, 1.0),
                ),
                summary=(
                    r"The sweep of $\param{d}$ from $2^{-128}$ to $2^{-1.5}$ at $\param{p} = 2$, the power of Cauchy's "
                    "flat function, without the slope."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("p", -8.0, 3.0, 0.1, ParamNotation.POW2),
                    ParamAxis("d", -128.0, -1.5, 0.5, ParamNotation.POW2),
                    ParamAxis("eps", 0.0, 0.0, 1.0),
                ),
                n_tuples=1000,
                summary=(
                    r"The pairs of $\param{p}$ from $2^{-8}$ to 8 and $\param{d}$ from $2^{-128}$ to $2^{-1.5}$, "
                    "without the slope."
                ),
            ),
        )

    def is_param_tuple_valid(self, p: float, d: float, eps: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return p > 0.0 and 0.0 <= d < math.exp(-1.0) and eps in (0.0, TINY_LINEAR_TERM_SLOPE)

    test_cases = (
        FormulaTestCase.value(params={"p": 2.0, "d": 0.0, "eps": 0.0}, x=0.5, c=0.0, expected=0.5 * math.exp(-4.0)),
        FormulaTestCase.value(
            params={"p": 0.5, "d": 0.1, "eps": 0.0}, x=0.81, c=0.0, expected=0.81 * math.exp(-1.0 / 0.9) - 0.1
        ),
        FormulaTestCase.value(params={"p": 2.0, "d": 0.25, "eps": 0.0}, x=0.0, c=0.0, expected=-0.25),  # u = 0
        # exp(-0.01^-2) underflows to 0, so f is -d on the band
        FormulaTestCase.value(params={"p": 2.0, "d": 2.0**-30, "eps": 0.0}, x=0.01, c=0.0, expected=-(2.0**-30)),
        # at d = 0, f is the linear term on the band
        FormulaTestCase.value(
            params={"p": 2.0, "d": 0.0, "eps": TINY_LINEAR_TERM_SLOPE},
            x=-0.01,
            c=0.0,
            expected=-0.01 * TINY_LINEAR_TERM_SLOPE,
            atol=0.0,
        ),
        FormulaTestCase.value(
            params={"p": 2.0, "d": 0.0, "eps": 0.0}, x=0.75, c=0.25, expected=0.5 * math.exp(-4.0)
        ),  # c moves it
        FormulaTestCase.invalid(params={"p": 0.0, "d": 0.0, "eps": 0.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "d": -0.1, "eps": 0.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "d": math.exp(-1.0), "eps": 0.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "d": 0.0, "eps": 2.0**-900}),
        FormulaTestCase.interval_bounds(params={"p": 2.0, "d": 0.0, "eps": 0.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class NonAnalyticSmoothFunctionPresentation(FormulaPresentation, formula=NonAnalyticSmoothFunction):
    """This class declares what a reader sees of `NonAnalyticSmoothFunction`."""

    param_presentations = (
        ParamPresentation("p", latex_symbol="p", meaning="The power in the exponent."),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                r"The level, at least 0 and below $e^{-1}$, the value at $\x - \c = 1$ before the level is "
                "subtracted."
            ),
        ),
        ParamPresentation("eps", latex_symbol=r"\varepsilon", meaning="The slope of the tiny linear term."),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"-\param{d} & \text{if } \tmp{u} = 0 \\ "
        r"\tmp{u} \, e^{-|\tmp{u}|^{-\param{p}}} - \param{d} + \param{eps} \, \tmp{u} & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = (
        r"A smooth function that is not analytic at $\x = \c$, where its derivatives of every order are 0, so "
        r"that in float64 it is flat on a band around that point, which widens as $\param{p}$ grows; the root "
        "lies at the band's center or, for a level above 0, beyond the band."
    )
    notes = (
        (
            r"Where $\param{eps} = 2^{-918}$, the tiny linear term keeps $f$ from being exactly 0 within about "
            r"$745^{-1 / \param{p}}$ of the root, where $e^{-|\tmp{u}|^{-\param{p}}}$ underflows to 0; where "
            r"$\param{eps} = 0$, the level $\param{d}$ moves the root out of that band."
        ),
        (
            r"At $\param{p} = 2$, the function before the level and the tiny linear term is Cauchy's flat "
            r"function in its odd form, $\tmp{u} \, e^{-\tmp{u}^{-2}}$."
        ),
    )
    param_conditions = (
        r"$\param{p} > 0$",
        r"$0 \le \param{d} < e^{-1}$, so that the root lies inside the interval",
        r"$\param{eps}$ is 0 or $2^{-918}$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
