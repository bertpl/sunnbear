"""This formula is the Jacobi elliptic function cn, ``cn(x - c)``, on an interval with 1 or more of its zeros."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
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
from sunnbear._core.utils.math_functions import jacobi_cn, jacobi_quarter_period

from .helpers import (
    HIGHEST_N_PERIODS,
    INCOMPLETE_INTEGRAL_DEFINITION,
    INCOMPLETE_INTEGRAL_NOTE,
    LOWEST_M1,
    QUARTER_PERIOD_AT_ONE_HALF,
)


class JacobiEllipticFunctionCnParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `JacobiEllipticFunctionCn`."""

    M1_IS_IN_RANGE = (
        r"$2^{-700} \le \param{m1} < 1$: at 1, the function would be a cosine; at $2^{-700}$, its slope at the roots "
        r"is only about $10^{-105}$, and for a much smaller $\param{m1}$, solvers that square a function value would "
        r"fail in float64"
    )
    N_IS_INTEGER_IN_RANGE = (
        r"$\param{n}$ is an integer from 0 to $2^{36}$, so that the nearest multiple of $K$ is found without an error "
        r"at every $\x$"
    )
    DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING = (
        r"$0 < \param{d1} < 2$ and $0 < \param{d2} < 2$, so that no root lies on a bound, and no further root "
        r"lies in the interval"
    )


class JacobiEllipticFunctionCn(Formula):
    """`JacobiEllipticFunctionCn` is ``cn(x - c)`` on ``[(1 - d1)*K, (4*n + 1 + d2)*K]``, with ``K`` its quarter period.

    ``cn`` is ``cos(phi(x))``, with ``phi`` the inverse function of the incomplete elliptic integral of the 1st kind
    ``F(phi)``, whose parameter is ``m = 1 - m1``. The zeros of ``cn`` are the odd multiples of ``K = F(pi/2)``, and its
    crests, where ``cn`` is 1 or -1, are the even multiples.

    - ``m1`` is the complementary parameter, from 2^-700 to below 1. The formula takes ``m1``, not ``m``, because ``m``
      as a float64 cannot come closer to 1 than about 1e-16.
    - ``n`` is the number of periods between the first and the last root, an integer from 0 to 2^36, so the interval
      holds ``2*n + 1`` roots.
    - ``d1`` is the distance from the first root, at ``K``, to the lower bound, and ``d2`` is the distance from the last
      root to the upper bound, both in quarter periods. Both are below 2, so that no further root lies in the interval.

    ``m1`` sets the form of the function: from ``m1 = 1/2`` on, it is close to a cosine. As ``m1`` nears 0, the function
    becomes a row of pulses, alternately up and down and ever further apart.

    The roots lie in the middle of the flat stretches between the pulses, where the absolute value of the slope is
    ``sqrt(m1)``.

    ``c`` shifts x, so the roots lie at the odd multiples of ``K``, plus ``c``.

    References:
        - NIST Digital Library of Mathematical Functions, §22.2 for the definition, and §22.16(i) for ``phi``, where the
          modulus ``k`` is ``sqrt(m)``. https://dlmf.nist.gov/22
    """

    number = (2, 7, 11, 2)
    name = "Jacobi elliptic function cn"
    stable_id = "bo1crce1"
    param_names = ("m1", "n", "d1", "d2")
    param_conditions = (JacobiEllipticFunctionCnParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, m1: float, n: float, d1: float, d2: float) -> float:
        """Evaluate ``cn(x - c)``."""
        return jacobi_cn(x - c, m1)

    def interval_bounds(self, m1: float, n: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[(1 - d1)*K, (4*n + 1 + d2)*K]``."""
        quarter_period = jacobi_quarter_period(m1)
        return ((1.0 - d1) * quarter_period, (4.0 * n + 1.0 + d2) * quarter_period)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 1 root or many roots, each with 2 ranges of ``m1``.

        - 1 root: ``n = 0``.
        - Many roots: ``n`` from 1 to 2^30.
        - Waves up to a row of pulses: ``m1`` from 2^-40 to 1. At 2^-40, the function is a row of pulses, and at 1/2,
          the function is close to a cosine. The end 1 is not valid.
        - Pulses far apart: ``m1`` from 2^-700 to 2^-40.

        In each recipe, ``d1`` and ``d2`` go from 0 to 2. Both ends are not valid.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("m1", -40.0, 0.0, 1.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.0, 2.0, 0.25),
                    ParamAxis("d2", 0.0, 2.0, 0.25),
                ),
                n_tuples=130,
                summary=(
                    "The interval holds 1 root, on a wave whose form ranges from nearly a cosine to a row of pulses."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("m1", -700.0, -40.0, 10.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.0, 2.0, 0.25),
                    ParamAxis("d2", 0.0, 2.0, 0.25),
                ),
                n_tuples=180,
                summary=(
                    "The interval holds 1 root, on the extremely flat stretch between 2 pulses. The flatter, the "
                    "harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("m1", -40.0, 0.0, 1.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.0, 2.0, 0.25),
                    ParamAxis("d2", 0.0, 2.0, 0.25),
                ),
                n_tuples=110,
                summary=(
                    "The interval holds many roots, on waves whose form ranges from nearly a cosine to a row of "
                    "pulses. More roots are harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("m1", -700.0, -40.0, 10.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.0, 2.0, 0.25),
                    ParamAxis("d2", 0.0, 2.0, 0.25),
                ),
                n_tuples=140,
                summary=(
                    "The interval holds many roots, on the extremely flat stretches between narrow pulses. These are "
                    "the hardest test problems of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, m1: float, n: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = JacobiEllipticFunctionCnParamConditions
        if not LOWEST_M1 <= m1 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.M1_IS_IN_RANGE)
        elif not (0.0 <= n <= HIGHEST_N_PERIODS and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        elif not (0.0 < d1 < 2.0 and 0.0 < d2 < 2.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # cn(0) = 1, on a crest
        FormulaTestCase.value(params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0}, x=0.0, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0}, x=0.25, c=0.25, expected=1.0),
        # cn(K) = 0; no float64 lies on the root
        FormulaTestCase.value(
            params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0},
            x=QUARTER_PERIOD_AT_ONE_HALF,
            c=0.0,
            expected=0.0,
            atol=1e-15,
        ),
        # next to m1 = 1, the function is close to a cosine
        FormulaTestCase.value(
            params={"m1": 1.0 - 2.0**-50, "n": 0.0, "d1": 1.0, "d2": 1.0},
            x=0.5,
            c=0.0,
            expected=math.cos(0.5),
            rtol=1e-12,
        ),
        # cn(K/2) = sqrt(k1/(1 + k1)), with k1 = sqrt(m1)
        FormulaTestCase.value(
            params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0},
            x=0.5 * QUARTER_PERIOD_AT_ONE_HALF,
            c=0.0,
            expected=math.sqrt(math.sqrt(0.5) / (1.0 + math.sqrt(0.5))),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"m1": 2.0**-701, "n": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 1.0, "n": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": -1.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 2.0**37, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d1": 0.0, "d2": 1.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d1": 2.0, "d2": 1.0}),  # another root on the lower bound
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 2.0}),
        FormulaTestCase.interval_bounds(
            params={"m1": 0.5, "n": 2.0, "d1": 1.5, "d2": 0.5},
            expected=(-0.5 * QUARTER_PERIOD_AT_ONE_HALF, 9.5 * QUARTER_PERIOD_AT_ONE_HALF),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class JacobiEllipticFunctionCnPresentation(FormulaPresentation, formula=JacobiEllipticFunctionCn):
    """This class declares what a reader sees of `JacobiEllipticFunctionCn`."""

    param_presentations = (
        ParamPresentation(
            "m1",
            latex_symbol="m_1",
            meaning="The complementary parameter $1 - m$, where $m$ is the usual parameter of the function. The closer "
            "$1 - m$ is to 0, the narrower the pulses compared to the stretches between them.",
        ),
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=r"The number of periods between the first and the last root. The interval holds $2 \param{n} + 1$ "
            "roots.",
        ),
        ParamPresentation(
            "d1",
            latex_symbol="d_1",
            meaning="The distance from the first root, at $K$, to the lower bound, in quarter periods.",
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning="The distance from the last root to the upper bound, in quarter periods."
        ),
    )
    definitions = (
        INCOMPLETE_INTEGRAL_DEFINITION,
        (r"\fn{\mathrm{cn}}(\x)", r"\cos(\fn{F}^{-1}(\x))"),
    )
    expression = r"\fn{\mathrm{cn}}(\x - \c)"
    interval = r"[(1 - \param{d1}) K, (4 \param{n} + 1 + \param{d2}) K]"
    summary = (
        "The Jacobi elliptic function cn, a periodic function whose parameter sets its form: close to a cosine at one "
        "end of the parameter's range, and a row of narrow pulses, alternately up and down, at the other end. The "
        "roots lie halfway between the crests, in extremely flat stretches if the pulses are narrow. The interval "
        "holds from 1 to very many roots."
    )
    notes = (
        INCOMPLETE_INTEGRAL_NOTE,
        r"$K = \fn{F}\left(\frac{\pi}{2}\right)$ is the quarter period. The zeros of $\fn{\mathrm{cn}}$ are the odd "
        r"multiples of $K$, and its crests, where it is 1 or -1, lie at the even multiples. At a zero, the absolute "
        r"value of the slope is $\sqrt{\param{m1}}$.",
        every_root_moves_by_c_note(),
        r"The formula reduces $\x - \c$ to its offset from the nearest multiple of $K$, with $K$ held to about 32 "
        r"digits, so that it keeps full precision next to a root many periods away from 0.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
