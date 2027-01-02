"""This formula is the Jacobi elliptic function sn, ``sn(x - c)``, on an interval with 1 or more of its zeros."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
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
from sunnbear._core.utils.math_functions import jacobi_quarter_period, jacobi_sn

from .helpers import INCOMPLETE_INTEGRAL_DEFINITION, INCOMPLETE_INTEGRAL_NOTE, QUARTER_PERIOD_AT_ONE_HALF


class JacobiEllipticFunctionSnParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `JacobiEllipticFunctionSn`."""

    M1_IS_IN_RANGE = (
        r"$0 < \param{m1} \le \frac{1}{2}$, because at $\frac{1}{2}$ the function is already close to "
        r"a sine, so that a larger $\param{m1}$ would hardly change its form"
    )
    N_IS_NON_NEGATIVE_INTEGER = r"$\param{n}$ is an integer of at least 0"
    DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING = (
        r"$0 < \param{d1} < 2$ and $0 < \param{d2} < 2$, so that no further root lies in the interval"
    )


class JacobiEllipticFunctionSn(Formula):
    """`JacobiEllipticFunctionSn` is ``sn(x - c)`` on ``[-d1*K, (4*n + d2)*K]``, with ``K`` its quarter period.

    ``sn`` is ``sin(phi(x))``, with ``phi`` the inverse function of the incomplete elliptic integral of the 1st kind
    ``F(phi)``, whose parameter is ``m = 1 - m1``. The zeros of ``sn`` are the even multiples of ``K = F(pi/2)``, and
    its crests, where ``sn`` is 1 or -1, are the odd multiples.

    - ``m1`` is the complementary parameter, above 0 and at most 1/2. The formula takes ``m1``, not ``m``, because ``m``
      as a float64 cannot come closer to 1 than about 1e-16.
    - ``n`` is the number of periods between the first and the last root, an integer of at least 0, so the interval
      holds ``2*n + 1`` roots.
    - ``d1`` is the distance from the first root, at 0, to the lower bound, and ``d2`` is the distance from the last
      root to the upper bound, both in quarter periods. Both are below 2, so that no further root lies in the interval.

    ``m1`` sets the form of the function: at ``m1 = 1/2``, it is close to a sine, and as ``m1`` nears 0, its crests get
    longer and flatter, up to nearly a square wave.

    ``c`` shifts x, so the roots lie at the even multiples of ``K``, plus ``c``.

    References:
        - NIST Digital Library of Mathematical Functions, §22.2 for the definition, and §22.15 for the inverse function,
          where the modulus ``k`` is ``sqrt(m)``. https://dlmf.nist.gov/22
    """

    number = (2, 7, 11, 1)
    name = "Jacobi elliptic function sn"
    stable_id = "u6ztjppw"
    param_names = ("m1", "n", "d1", "d2")
    param_conditions = (JacobiEllipticFunctionSnParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, m1: float, n: float, d1: float, d2: float) -> float:
        """Evaluate ``sn(x - c)``."""
        return jacobi_sn(x - c, m1)

    def interval_bounds(self, m1: float, n: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-d1*K, (4*n + d2)*K]``."""
        quarter_period = jacobi_quarter_period(m1)
        return (-d1 * quarter_period, (4.0 * n + d2) * quarter_period)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 1 root and many roots, each on a wave with long crests and on a nearly square wave.

        - 1 root: ``n = 0``.
        - Many roots: ``n`` from 1 to 2^30 on a wave with long crests, and from 1 to 2^20 on a nearly square wave,
          because the difficulty on a nearly square wave levels off as ``n`` grows.
        - Long crests: ``m1`` from 2^-30, where the crests are long, to 1/2, where the wave is close to a sine.
        - Nearly square wave: ``m1`` from 2^-1000 to 2^-50.

        In each recipe, ``d1`` and ``d2`` go from 1/4 to 7/4.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("m1", -30.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.25, 1.75, 0.25),
                    ParamAxis("d2", 0.25, 1.75, 0.25),
                ),
                n_tuples=90,
                summary="The interval holds 1 root, on a wave between a sine and one with long, flat crests.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("m1", -1000.0, -50.0, 50.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.25, 1.75, 0.25),
                    ParamAxis("d2", 0.25, 1.75, 0.25),
                ),
                n_tuples=70,
                summary="The interval holds 1 root, on a wave that is nearly a square wave.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("m1", -30.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.25, 1.75, 0.25),
                    ParamAxis("d2", 0.25, 1.75, 0.25),
                ),
                n_tuples=90,
                summary=(
                    "The interval holds many roots, on waves between a sine and one with long, flat crests. More roots "
                    "are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("m1", -1000.0, -50.0, 50.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 20.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.25, 1.75, 0.25),
                    ParamAxis("d2", 0.25, 1.75, 0.25),
                ),
                n_tuples=90,
                summary="The interval holds many roots, on waves that are nearly square. More roots are harder.",
            ),
        )

    def check_param_tuple_validity(self, m1: float, n: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = JacobiEllipticFunctionSnParamConditions
        if not 0.0 < m1 <= 0.5:
            return ParamTupleValidity.new_invalid(conditions.M1_IS_IN_RANGE)
        elif not (n >= 0.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_NON_NEGATIVE_INTEGER)
        elif not (0.0 < d1 < 2.0 and 0.0 < d2 < 2.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0}, x=0.25, c=0.25, expected=0.0),
        # sn(K) = 1, on a crest
        FormulaTestCase.value(
            params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0},
            x=QUARTER_PERIOD_AT_ONE_HALF,
            c=0.0,
            expected=1.0,
            rtol=1e-15,
        ),
        # sn(K/2) = 1/sqrt(1 + sqrt(m1))
        FormulaTestCase.value(
            params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0},
            x=0.5 * QUARTER_PERIOD_AT_ONE_HALF,
            c=0.0,
            expected=1.0 / math.sqrt(1.0 + math.sqrt(0.5)),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"m1": 0.0, "n": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.75, "n": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": -1.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d1": 0.0, "d2": 1.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d1": 2.0, "d2": 1.0}),  # another root on the lower bound
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d1": 1.0, "d2": 2.0}),
        FormulaTestCase.interval_bounds(
            params={"m1": 0.5, "n": 2.0, "d1": 1.0, "d2": 0.5},
            expected=(-QUARTER_PERIOD_AT_ONE_HALF, 8.5 * QUARTER_PERIOD_AT_ONE_HALF),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class JacobiEllipticFunctionSnPresentation(FormulaPresentation, formula=JacobiEllipticFunctionSn):
    """This class declares what a reader sees of `JacobiEllipticFunctionSn`."""

    param_presentations = (
        ParamPresentation(
            "m1",
            latex_symbol="m_1",
            meaning="The complementary parameter $1 - m$, where $m$ is the usual parameter of the function. The closer "
            "$1 - m$ is to 0, the longer and flatter the crests.",
        ),
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=r"The number of periods between the first and the last root. The interval holds $2 \param{n} + 1$ "
            "roots.",
        ),
        ParamPresentation(
            "d1", latex_symbol="d_1", meaning="The distance from the first root to the lower bound, in quarter periods."
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning="The distance from the last root to the upper bound, in quarter periods."
        ),
    )
    definitions = (
        INCOMPLETE_INTEGRAL_DEFINITION,
        (r"\fn{\mathrm{sn}}(\x)", r"\sin(\fn{F}^{-1}(\x))"),
    )
    expression = r"\fn{\mathrm{sn}}(\x - \c)"
    interval = r"[-\param{d1} K, (4 \param{n} + \param{d2}) K]"
    summary = (
        "The Jacobi elliptic function sn, a periodic function whose parameter sets its form: close to a sine at one "
        "end of the parameter's range, and nearly a square wave, with long and flat crests, at the other end. The "
        "interval holds from 1 to very many roots."
    )
    notes = (
        INCOMPLETE_INTEGRAL_NOTE,
        r"$K = \fn{F}\left(\frac{\pi}{2}\right)$ is the quarter period. The zeros of $\fn{\mathrm{sn}}$ are the even "
        r"multiples of $K$, and its crests lie at the odd multiples.",
        every_root_moves_by_c_note(),
        r"The function never jumps: for an extremely small $\param{m1}$, it is $\tanh(\x)$ next to the root at 0, and "
        r"it has the same form, up to its sign, next to each of its other roots, however long the crests are.",
        r"The formula reduces $\x - \c$ to its offset from the nearest multiple of $K$, with $K$ held to about 32 "
        r"digits, so that it keeps full precision next to a root many periods away from 0.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
