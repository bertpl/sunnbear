"""This formula is the Jacobi elliptic function dn minus its value at the first root, with 1 root or many roots."""

import math

from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason, every_root_moves_by_c_note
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
from sunnbear._core.utils.math_functions import jacobi_dn_difference, jacobi_quarter_period, offset_from_root

from .helpers import (
    HIGHEST_N_PERIODS,
    INCOMPLETE_INTEGRAL_DEFINITION,
    INCOMPLETE_INTEGRAL_NOTE,
    LOWEST_M1,
    QUARTER_PERIOD_AT_ONE_HALF,
)

# Closer than this to a crest or to a lowest point, a tiny change of ``c`` already changes the number of roots in the
# interval, so the range of ``c`` is too narrow for a valid test problem.
_LOWEST_DISTANCE_FROM_CREST_AND_LOWEST_POINT = 2.0**-20


class JacobiEllipticFunctionDnParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `JacobiEllipticFunctionDn`."""

    M1_IS_IN_RANGE = (
        r"$2^{-1000} \le \param{m1} < 1$: at 1, the function would be constant, and below $2^{-1022}$, $\param{m1}$ is "
        "subnormal and loses its precision"
    )
    N_IS_INTEGER_IN_RANGE = (
        r"$\param{n}$ is an integer from 0 to $2^{36}$, so that the nearest multiple of $K$ is found without an error "
        r"at every $\x$"
    )
    D2_IS_BETWEEN_0_AND_1 = (
        r"$0 < \param{d2} < 1$, so that the last crest in the interval is the one at $2 \param{n} K$"
    )
    FIRST_ROOT_LIES_BETWEEN_CREST_AND_LOWEST_POINT = (
        r"$2^{-20} \le |\param{d}| \le K - 2^{-20}$, so that the first root lies between the crest at 0 and the lowest "
        rf"point at $K$, which is at most about 348, and away from both, {c_range_too_narrow_reason()}"
    )
    FUNCTION_IS_POSITIVE_THEN_NEGATIVE_AT_BOUNDS = (
        r"$f$ is positive at the lower bound and negative at the upper bound, for $\c = 0$: the upper bound lies "
        r"further from its nearest crest than the first root from the crest at 0"
    )


class JacobiEllipticFunctionDn(Formula):
    """`JacobiEllipticFunctionDn` is ``dn(x - c) - dn(r)`` on ``[0, 2*(n + d2)*K]``, with ``2*K`` the period of ``dn``.

    ``dn(x)`` is ``sqrt(1 - m*sin(phi(x))^2)``, with ``phi`` the inverse function of the incomplete elliptic integral of
    the 1st kind ``F(phi)``, whose parameter is ``m = 1 - m1``. The crests of ``dn``, where it is 1, are the even
    multiples of ``K = F(pi/2)``, and its lowest points, where it is ``sqrt(m1)``, are the odd multiples.

    - ``m1`` is the complementary parameter, from 2^-1000 to below 1. The formula takes ``m1``, not ``m``, because ``m``
      as a float64 cannot come closer to 1 than about 1e-16.
    - ``n`` is the number of periods between the first crest, at 0, and the last one, an integer from 0 to 2^36.
    - ``d`` places the first root ``r``, between the crest at 0 and the lowest point at ``K``: ``r = d`` for ``d > 0``,
      and ``r = K + d`` for ``d < 0``. A root extremely close to either point then keeps its exact distance to that
      point.

      The root lies at least 2^-20 from both points.
    - ``d2`` is the distance from the last crest to the upper bound, in periods.

    The function crosses the level ``dn(r)`` at the distance ``r`` on each side of every crest. A tuple is valid only if
    the function lies below the level at the upper bound, so the interval holds ``2*n + 1`` roots.

    ``m1`` sets the form of the function: from ``m1 = 1/2`` on, it is close to a cosine wave around a constant. As
    ``m1`` nears 0, the function becomes a row of pulses that all point up, ever further apart, with extremely flat
    stretches between them.

    ``c`` shifts x, so every root moves by ``c``.

    The formula computes the difference with `jacobi_dn_difference`, which writes it as a product by the addition
    theorem of ``dn``, so that no terms cancel next to a root.

    References:
        - NIST Digital Library of Mathematical Functions, §22.2 for the definition, §22.16(i) for ``phi``, and §22.8(i)
          for the addition theorem, where the modulus ``k`` is ``sqrt(m)``. https://dlmf.nist.gov/22
    """

    number = (2, 7, 11, 3)
    name = "Jacobi elliptic function dn"
    stable_id = "d2svby6q"
    param_names = ("m1", "n", "d", "d2")
    param_conditions = (JacobiEllipticFunctionDnParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, m1: float, n: float, d: float, d2: float) -> float:
        """Evaluate ``dn(x - c) - dn(r)``."""
        if d > 0.0:
            r = d
        else:
            r = jacobi_quarter_period(m1) + d
        return jacobi_dn_difference(x - c, offset_from_root(x, c, r), r, m1)

    def interval_bounds(self, m1: float, n: float, d: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[0, 2*(n + d2)*K]``."""
        return (0.0, 2.0 * (n + d2) * jacobi_quarter_period(m1))

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 3 with 1 root, each at a different place on the curve, and 1 with many pulses.

        - Close to a crest: ``n = 0``, with ``d`` from 2^-20 to 1/4, ``m1`` from 2^-60 to 1, and ``d2`` from 0 to 1.
          The upper end of ``m1`` and both ends of ``d2`` are not valid.
        - On the side of a pulse: ``n = 0``, with ``d`` from 1/2 to 2^8 and ``m1`` from 2^-700 to 2^-20. The interval
          ends at a lowest point, at ``d2 = 1/2``.

          The largest values of ``d`` are not valid, because they lie beyond the lowest point, which lies further out
          for a smaller ``m1``, up to about 244.
        - Close to a lowest point: ``n = 0``, with ``d`` from -1 to -2^-20, ``m1`` from 2^-700 to 2^-10, and
          ``d2 = 1/2``.
        - Many pulses: ``n`` from 1 to 2^30, with ``d`` from 2^-4 to 2^8, ``m1`` from 2^-700 to 2^-20, and ``d2`` from
          0 to 1. Here too, the largest values of ``d`` and both ends of ``d2`` are not valid.

        ``m1`` stops at 2^-700, because a smaller ``m1`` hardly changes the difficulty.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("m1", -60.0, 0.0, 1.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 0.0, 1.0, 0.1),
                ),
                n_tuples=110,
                summary=(
                    "The root lies close to a crest, where the function is nearly flat. The closer, the harder the "
                    "test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("m1", -700.0, -20.0, 10.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -1.0, 8.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d2", 0.5, 0.5, 1.0),
                ),
                n_tuples=190,
                summary=(
                    "The root lies on the side of a pulse, up to far out on its nearly flat tail. The further out, the "
                    "harder the test problems, until the difficulty levels off."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("m1", -700.0, -10.0, 10.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, 0.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("d2", 0.5, 0.5, 1.0),
                ),
                n_tuples=100,
                summary=(
                    "The root lies close to the lowest point between 2 pulses, where the function is extremely flat "
                    "for pulses that lie far apart. Pulses even further apart hardly change the difficulty."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("m1", -700.0, -20.0, 10.0, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", -4.0, 8.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d2", 0.0, 1.0, 0.1),
                ),
                n_tuples=170,
                summary=(
                    "The interval holds many pulses, and each of them except the first crosses the level twice. The "
                    "roots lie from close to the crests to far down the tails. Pulses even further apart hardly change "
                    "the difficulty."
                ),
            ),
        )

    def check_param_tuple_validity(self, m1: float, n: float, d: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = JacobiEllipticFunctionDnParamConditions
        if not LOWEST_M1 <= m1 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.M1_IS_IN_RANGE)
        elif not (0.0 <= n <= HIGHEST_N_PERIODS and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        elif not 0.0 < d2 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D2_IS_BETWEEN_0_AND_1)

        lowest_distance = _LOWEST_DISTANCE_FROM_CREST_AND_LOWEST_POINT
        if not lowest_distance <= abs(d) <= jacobi_quarter_period(m1) - lowest_distance:
            return ParamTupleValidity.new_invalid(conditions.FIRST_ROOT_LIES_BETWEEN_CREST_AND_LOWEST_POINT)

        params = (m1, n, d, d2)
        a, b = self.interval_bounds(*params)
        if not self.parametrized_fun(a, 0.0, *params) > 0.0 > self.parametrized_fun(b, 0.0, *params):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_POSITIVE_THEN_NEGATIVE_AT_BOUNDS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # the first root, at c = 0 and shifted
        FormulaTestCase.value(params={"m1": 0.5, "n": 0.0, "d": 0.5, "d2": 0.5}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"m1": 0.5, "n": 0.0, "d": 0.5, "d2": 0.5}, x=0.75, c=0.25, expected=0.0),
        # dn(0) = 1, dn(K/2) = m1^(1/4) and dn(K) = m1^(1/2)
        FormulaTestCase.value(
            params={"m1": 0.5, "n": 0.0, "d": 0.5 * QUARTER_PERIOD_AT_ONE_HALF, "d2": 0.5},
            x=0.0,
            c=0.0,
            expected=1.0 - 0.5**0.25,
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"m1": 0.5, "n": 0.0, "d": -0.5 * QUARTER_PERIOD_AT_ONE_HALF, "d2": 0.5},
            x=QUARTER_PERIOD_AT_ONE_HALF,
            c=0.0,
            expected=0.5**0.5 - 0.5**0.25,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"m1": 2.0**-1001, "n": 0.0, "d": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m1": 1.0, "n": 0.0, "d": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": -1.0, "d": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.5, "d": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 2.0**37, "d": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d": 0.5, "d2": 0.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d": 0.5, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d": 0.0, "d2": 0.5}),  # the root on the lowest point
        # the root closer than 2^-20 to the crest, then to the lowest point, with a negative and with a positive d
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d": 2.0**-21, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d": -(2.0**-21), "d2": 0.5}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d": QUARTER_PERIOD_AT_ONE_HALF - 2.0**-21, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d": 2.0, "d2": 0.5}),  # the root beyond the lowest point
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d": -2.0, "d2": 0.5}),  # the root left of the crest
        # f is positive at both bounds: the upper bound is too close to the crest at 0, or to the next one
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d": 1.0, "d2": 0.125}),
        FormulaTestCase.invalid(params={"m1": 0.5, "n": 0.0, "d": 1.0, "d2": 0.875}),
        FormulaTestCase.interval_bounds(
            params={"m1": 0.5, "n": 2.0, "d": 0.5, "d2": 0.25}, expected=(0.0, 4.5 * QUARTER_PERIOD_AT_ONE_HALF)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class JacobiEllipticFunctionDnPresentation(FormulaPresentation, formula=JacobiEllipticFunctionDn):
    """This class declares what a reader sees of `JacobiEllipticFunctionDn`."""

    param_presentations = (
        ParamPresentation(
            "m1",
            latex_symbol="m_1",
            meaning="The complementary parameter $1 - m$, where $m$ is the usual parameter of the function. The closer "
            "$1 - m$ is to 0, the further apart the pulses, and the lower the function between them.",
        ),
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=r"The number of further periods in the interval, which holds $2 \param{n} + 1$ roots.",
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"Places the first root, at $\c = 0$. Above 0, it is the distance from the crest at 0 to the root; "
            r"below 0, $-\param{d}$ is the distance from the root to the lowest point at $K$.",
        ),
        ParamPresentation(
            "d2",
            latex_symbol="d_2",
            meaning=r"The distance from the last crest to the upper bound, in periods. At $\frac{1}{2}$, the interval "
            "ends at a lowest point.",
        ),
    )
    definitions = (
        INCOMPLETE_INTEGRAL_DEFINITION,
        (r"\fn{\mathrm{sn}}(\x)", r"\sin(\fn{F}^{-1}(\x))"),
        (r"\fn{\mathrm{dn}}(\x)", r"\sqrt{1 - (1 - \param{m1}) \, \fn{\mathrm{sn}}(\x)^2}"),
        (
            r"\tmp{r}",
            r"\begin{cases} \param{d} & \text{for}\: \param{d} > 0 \\ K + \param{d} & \text{for}\: \param{d} < 0 "
            r"\end{cases}",
        ),
    )
    expression = r"\fn{\mathrm{dn}}(\x - \c) - \fn{\mathrm{dn}}(\tmp{r})"
    interval = r"[0, 2 (\param{n} + \param{d2}) K]"
    summary = (
        "The Jacobi elliptic function dn minus a level. The function is periodic and always positive, and its "
        "parameter sets its form: close to a cosine wave around a constant at one end of the parameter's range, and a "
        "row of narrow pulses that all point up at the other end. The interval holds from 1 to very many roots."
    )
    notes = (
        INCOMPLETE_INTEGRAL_NOTE,
        r"$K = \fn{F}\left(\frac{\pi}{2}\right)$ is half the period of $\fn{\mathrm{dn}}$. The crests of "
        r"$\fn{\mathrm{dn}}$, where it is 1, lie at the even multiples of $K$, and its lowest points, where it is "
        r"$\sqrt{\param{m1}}$, at the odd multiples. At $\c = 0$, the roots lie at a distance $\tmp{r}$ on either side "
        r"of each crest.",
        every_root_moves_by_c_note(),
        r"The formula computes the difference of the 2 values of $\fn{\mathrm{dn}}$ as a product with factors that are "
        r"0 at the roots, by the addition theorem of $\fn{\mathrm{dn}}$, and holds $K$ to about 32 digits. So $f$ "
        r"keeps full precision next to every root, also many periods away from 0.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
