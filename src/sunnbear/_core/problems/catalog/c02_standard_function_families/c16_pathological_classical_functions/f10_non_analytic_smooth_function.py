"""This formula is a smooth function whose derivatives of every order are 0 at its root, so it is not analytic there."""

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
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE, tiny_linear_term


class NonAnalyticSmoothFunctionParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `NonAnalyticSmoothFunction`."""

    P_IS_POSITIVE = r"$\param{p} > 0$"
    ROOT_IS_INSIDE_INTERVAL = r"$0 \le \param{d} < e^{-1}$, so that the root lies inside the interval"


class NonAnalyticSmoothFunction(Formula):
    """`NonAnalyticSmoothFunction` is ``u*exp(-abs(u)^(-p)) - d + TINY_LINEAR_TERM_SLOPE*u`` on ``[-1, 1]``.

    The formula uses ``u = x - c``.

    At ``u = 0``, f is ``-d``. The function ``h(u) = u*exp(-abs(u)^(-p))`` is smooth, and every derivative of it is 0 at
    ``u = 0``, so its Taylor series there is 0 although ``h`` is not: ``h`` is smooth but not analytic at its root. At
    ``p = 2, d = 0``, f is Cauchy's flat function in the odd form ``x*exp(-x^-2)``, apart from the tiny linear term.

    At the bounds, ``abs(u)^(-p)`` is 1 for every ``p``, so ``h(-1) = -exp(-1)`` and ``h(1) = exp(-1)``.

    - ``p`` is positive: the power in the exponent. A larger ``p`` makes ``h`` flatter next to 0 and steeper beyond.
    - ``d`` is the level, at least 0 and below ``exp(-1)``, so that f is positive at the upper bound at ``c = 0`` and
      the root lies inside the interval.

    ``c`` shifts x by ``c`` itself.

    In float64, ``exp(-abs(u)^(-p))`` is exactly 0 for ``abs(u)`` below about ``745^(-1/p)``, 0.037 at ``p = 2``, so
    without a level or the tiny linear term f would be exactly 0 on that band around its root:

    - **at ``d = 0``,** f is the tiny linear term alone on the band, so its sign changes exactly at the root 0, and f is
      exactly 0 only within about 5e-48 of it, where the term underflows too;
    - **at a level ``d > 0``,** the root lies out of the band, on which f rounds to ``-d``. The term is too small to
      change f on the band.
    """

    number = (2, 16, 10)
    name = "Non-analytic smooth function"
    stable_id = "zxb42klc"
    param_names = ("p", "d")
    param_conditions = (NonAnalyticSmoothFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, d: float) -> float:
        """Evaluate ``u*exp(-abs(u)^(-p)) - d + TINY_LINEAR_TERM_SLOPE*u`` at ``u = x - c``."""
        u = x - c
        abs_u = abs(u)
        if abs_u == 0.0:
            return -d
        # exp(-t) is exactly 0 in float64 for t above about 745.13, so on the band where abs(u)^(-p) exceeds 746, f is
        # -d plus the tiny linear term; the comparison uses abs(u)^p, because abs(u)^(-p) overflows next to u = 0, and
        # plain Python, unlike numba-compiled code, raises on that overflow
        elif abs_u**p < 1.0 / 746.0:
            return -d + tiny_linear_term(u)
        else:
            return u * math.exp(-(abs_u ** (-p))) - d + tiny_linear_term(u)

    def interval_bounds(self, p: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 sweeps of ``p``, a sweep of ``d``, and a spread subset of the pairs of ``p`` and ``d``.

        - The wide sweep of ``p``: from 2^-8 to 2^3, by factors of 2^0.1, at ``d = 0``, which puts the root at 0, where
          every derivative of ``h`` is 0:

          - at 2^-8, ``abs(u)^(-p)`` lies between 1 and about 1.1 for every ``abs(u)`` of at least 2^-39, the width that
            bisection's 40 halvings of the interval resolve, so f is close to the line ``u*exp(-1)``;
          - at 2^3, the band where ``exp(-abs(u)^(-p))`` underflows reaches 0.44 on each side of the root, close to half
            the interval.
        - The sweep of ``d``: from 2^-128 to 2^-2, by factors of 2, at ``p = 2``, the power of Cauchy's flat function.
          Below about 2^-120, at each ``p``, the core solver configs spend about as many evaluations at every ``d``. The
          sweep ends at 2^-2, the largest level of its grid below ``exp(-1)``.
        - The subset: 1000 pairs of ``p`` on the axis of its wide sweep and ``d`` from 2^-128 to 2^-1.5 by factors of
          2^0.5, so that the subset holds a level at every power.
        - The finer sweep of ``p``: from 2^-2.9 to 2^-2, by factors of 2^0.02, at ``d = 0``. The core solver configs
          spend the most evaluations near its upper end, so a smaller step than in the wide sweep gives more of the
          hardest test problems.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("p", -8.0, 3.0, 0.1, ParamNotation.POW2), ParamAxis("d", 0.0, 0.0, 1.0)),
                summary=(
                    "From almost a straight line to a function that is flat over almost half the interval, with the "
                    "root at the center. The difficulty peaks between these extremes."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("p", 2.0, 2.0, 1.0), ParamAxis("d", -128.0, -2.0, 1.0, ParamNotation.POW2)),
                summary=(
                    "Cauchy's flat function, with the root anywhere from its extremely flat part to near the upper "
                    "bound. The flatter the function at the root, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("p", -8.0, 3.0, 0.1, ParamNotation.POW2),
                    ParamAxis("d", -128.0, -1.5, 0.5, ParamNotation.POW2),
                ),
                n_tuples=1000,
                summary=(
                    "From almost a straight line to a function with a wide flat part, with the root anywhere from "
                    "almost at the center to near the upper bound. Test problems are harder at lower levels, which put "
                    "the root closer to the center."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("p", -2.9, -2.0, 0.02, ParamNotation.POW2), ParamAxis("d", 0.0, 0.0, 1.0)),
                summary=(
                    "The root lies at the center, and the function is extremely flat only very close to it. Test "
                    "problems are among the hardest of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = NonAnalyticSmoothFunctionParamConditions
        if not p > 0.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE)
        elif not 0.0 <= d < math.exp(-1.0):
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"p": 2.0, "d": 0.0}, x=0.5, c=0.0, expected=0.5 * math.exp(-4.0)),
        FormulaTestCase.value(params={"p": 0.5, "d": 0.1}, x=0.81, c=0.0, expected=0.81 * math.exp(-1.0 / 0.9) - 0.1),
        FormulaTestCase.value(params={"p": 2.0, "d": 0.25}, x=0.0, c=0.0, expected=-0.25),  # u = 0
        # exp(-0.01^-2) underflows to 0, so f is -d on the band
        FormulaTestCase.value(params={"p": 2.0, "d": 2.0**-30}, x=0.01, c=0.0, expected=-(2.0**-30)),
        # at d = 0, f is the linear term on the band
        FormulaTestCase.value(
            params={"p": 2.0, "d": 0.0},
            x=-0.01,
            c=0.0,
            expected=-0.01 * TINY_LINEAR_TERM_SLOPE,
            atol=0.0,
        ),
        FormulaTestCase.value(params={"p": 2.0, "d": 0.0}, x=0.75, c=0.25, expected=0.5 * math.exp(-4.0)),  # c moves it
        FormulaTestCase.invalid(params={"p": 0.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "d": -0.1}),
        FormulaTestCase.invalid(params={"p": 2.0, "d": math.exp(-1.0)}),
        FormulaTestCase.interval_bounds(params={"p": 2.0, "d": 0.0}, expected=(-1.0, 1.0)),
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
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"-\param{d} & \text{if } \tmp{u} = 0 \\ "
        r"\tmp{u} \, e^{-|\tmp{u}|^{-\param{p}}} - \param{d} + \tinylinearterm{\tmp{u}} & \text{otherwise} "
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
            r"At $\param{d} = 0$, $e^{-|\tmp{u}|^{-\param{p}}}$ underflows to 0 within about $745^{-1 / \param{p}}$ "
            r"of the root, so $f$ is $\tinylinearterm{\tmp{u}}$ alone there. A level above 0 moves the root out of "
            r"that band; at such a level, $\tinylinearterm{\tmp{u}}$ is too small to change $f$ on the band."
        ),
        (
            r"At $\param{p} = 2$, the function before the level and the tiny linear term is Cauchy's flat "
            r"function in its odd form, $\tmp{u} \, e^{-\tmp{u}^{-2}}$."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
