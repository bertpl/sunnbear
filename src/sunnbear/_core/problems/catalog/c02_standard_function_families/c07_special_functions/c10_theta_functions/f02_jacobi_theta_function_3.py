"""This formula is the 3rd Jacobi theta function minus its value at the first root."""

import math

from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason, every_root_moves_by_c_note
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
from sunnbear._core.utils.math_functions import (
    LOWEST_ABS_FUNCTION_VALUE,
    jacobi_theta_3_difference,
    offset_from_root,
)

# `_HIGHEST_N_PERIODS` keeps x below 1e12, up to which `jacobi_theta_3_difference` is verified.
_HIGHEST_N_PERIODS = 2.0**36
# Closer than this to a crest or to a lowest point, a tiny change of ``c`` already changes the number of roots in the
# interval, so the range of ``c`` is too narrow for a valid test problem.
_LOWEST_DISTANCE_FROM_CREST_AND_LOWEST_POINT = 2.0**-20


class JacobiThetaFunction3ParamConditions(ParamConditionsEnum):
    """`JacobiThetaFunction3ParamConditions` holds the conditions on the parameters of `JacobiThetaFunction3`."""

    Q1_IS_BETWEEN_0_AND_1 = r"$0 < \param{q1} < 1$, because the nome $1 - \param{q1}$ lies between 0 and 1"
    N_IS_INTEGER_IN_RANGE = (
        r"$\param{n}$ is an integer from 0 to $2^{36}$, so that $\x$ stays below $10^{12}$, up to which the "
        r"computation of $\fn{\vartheta_3}$ is verified"
    )
    FIRST_ROOT_LIES_BETWEEN_CREST_AND_LOWEST_POINT = (
        r"$2^{-20} \le |\param{d}| \le \frac{\pi}{2} - 2^{-20}$, so that the first root lies between a crest and the "
        rf"lowest point next to it, and away from both, {c_range_too_narrow_reason()}"
    )
    D2_IS_BETWEEN_0_AND_1 = (
        r"$0 < \param{d2} < 1$, so that the last crest in the interval is the one at $\param{n} \pi$"
    )
    FUNCTION_IS_NEGATIVE_AT_UPPER_BOUND = (
        r"$f$ is negative at the upper bound, for $\c = 0$: that bound lies further from its nearest crest than the "
        r"first root from the crest at 0"
    )
    VALUES_AT_LOWEST_POINTS_ARE_SQUARABLE = (
        r"$f$ is at most $-10^{-150}$ at its lowest points, because some solvers square its values, and the square of "
        r"a smaller value could underflow. So for a tiny $\param{q1}$, the root cannot lie far down the side of a peak"
    )


class JacobiThetaFunction3(Formula):
    """`JacobiThetaFunction3` is ``theta_3(x - c, q) - theta_3(r, q)`` on ``[0, (n + d2)*pi]``, with ``q = 1 - q1``.

    ``theta_3(x, q) = 1 + 2*q*cos(2*x) + 2*q^4*cos(4*x) + 2*q^9*cos(6*x) + ...`` has the period ``pi``. Its crests are
    the multiples of ``pi``, and its lowest points lie halfway between them. It is always positive, so the formula
    subtracts a level: the value at the first root ``r``.

    - ``q1`` is the distance of the nome ``q`` to 1, between 0 and 1. The formula takes ``q1``, not ``q``, because ``q``
      as a float64 cannot come closer to 1 than about 1e-16.

      For a ``q1`` close to 1, the function is close to a cosine. As ``q1`` nears 0, the function becomes a row of
      narrow peaks, whose width is about ``sqrt(q1)``, with extremely flat stretches between them.
    - ``n`` is the number of periods in the interval beyond the first one, an integer from 0 to 2^36. A tuple is valid
      only if the function is negative at the upper bound, so the interval holds ``2*n + 1`` roots.
    - ``d`` places the first root between the crest at 0 and the lowest point at ``pi/2``. For ``d > 0``, the root lies
      at a distance ``d`` right of the crest: ``r = d``. For ``d < 0``, it lies at a distance ``-d`` left of the lowest
      point: ``r = pi/2 + d``. The root lies at least 2^-20 from both points.
    - ``d2`` is the distance from the last crest to the upper bound, in periods of length ``pi``. At 1/2, the interval
      ends at a lowest point.

    The roots lie at a distance ``r`` on either side of each crest. ``c`` shifts x, so every root moves by ``c``.

    The formula computes the difference with `jacobi_theta_3_difference`, which writes each term of the difference of 2
    series as a product with a factor that is 0 at the root, so that nothing cancels next to a root.

    References:
        - NIST Digital Library of Mathematical Functions, §20.2(i), equation 20.2.3 for the definition.
          https://dlmf.nist.gov/20.2
    """

    number = (2, 7, 10, 2)
    name = "Jacobi theta function 3"
    stable_id = "gzyy7khs"
    param_names = ("q1", "n", "d", "d2")
    param_conditions = (JacobiThetaFunction3ParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, q1: float, n: float, d: float, d2: float) -> float:
        """Evaluate ``theta_3(x - c, 1 - q1) - theta_3(r, 1 - q1)``."""
        if d > 0.0:
            r = d
        else:
            r = 0.5 * math.pi + d
        return jacobi_theta_3_difference(x - c, offset_from_root(x, c, r), r, q1)

    def interval_bounds(self, q1: float, n: float, d: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[0, (n + d2)*pi]``."""
        return (0.0, (n + d2) * math.pi)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 3 with a peak of a different width, 1 with a root in a flat stretch, and 1 with many peaks.

        - Wide peaks: ``q1`` from 0.2 to 1, with ``d`` from 2^-20 to 1/2. The upper end of ``q1`` is not valid.
        - Narrow peaks: ``q1`` from 2^-20 to 1/8, with ``d`` from 2^-10 to 1.
        - Extremely narrow peaks: ``q1`` from 2^-40 to 2^-20, with ``d`` from 2^-20 to 2^-5.
        - Next to the lowest point: ``q1`` up to 0.1, with ``d`` from -1/8 to -2^-20. The sweep over ``q1`` starts at 0,
          which is not valid.
        - Many narrow peaks: ``n`` from 1 to 2^30, with ``q1`` from 2^-30 to 1/8 and ``d`` from 2^-15 to 1. ``q1`` goes
          no lower, because narrower peaks far from 0 are hardly wider than the spacing of the floats.

        In the recipes of wide peaks and of narrow peaks around 1 root, ``d2`` goes from 0 to 1, and both ends are not
        valid. In the others, it is 1/2.

        In the recipes of narrow peaks, a large ``d`` is not valid for a small ``q1``, because the root would lie so far
        down the side of a peak that the formula hardly falls below 0.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q1", 0.2, 1.0, 0.05),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 0.0, 1.0, 0.1),
                ),
                n_tuples=60,
                summary=(
                    "The peaks are wide, nearly those of a cosine for the smallest nomes, and the root lies close to a "
                    "crest or on its flank."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q1", -20.0, -3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -10.0, 0.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d2", 0.0, 1.0, 0.1),
                ),
                n_tuples=130,
                summary=(
                    "The peak is narrow, and the root lies between its crest and far down its side. The further down, "
                    "the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q1", -40.0, -20.0, 0.5, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, -5.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d2", 0.5, 0.5, 1.0),
                ),
                n_tuples=170,
                summary=(
                    "The peak is extremely narrow, with a wide flat stretch beside it, and the root lies between its "
                    "crest and far down its side. The further down, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q1", 0.0, 0.1, 0.005),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, -3.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("d2", 0.5, 0.5, 1.0),
                ),
                n_tuples=90,
                summary=(
                    "The root lies close to the lowest point between 2 narrow peaks, where the function is extremely "
                    "flat. The closer, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q1", -30.0, -3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", -15.0, 0.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d2", 0.5, 0.5, 1.0),
                ),
                n_tuples=180,
                summary=(
                    "The interval holds from 1 to extremely many narrow peaks besides the first one. The further down "
                    "the side of a peak the root lies, the harder the test problems. Narrower peaks far from 0 would "
                    "hardly be wider than the spacing of the floats."
                ),
            ),
        )

    def check_param_tuple_validity(self, q1: float, n: float, d: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = JacobiThetaFunction3ParamConditions
        if not 0.0 < q1 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.Q1_IS_BETWEEN_0_AND_1)
        elif not (0.0 <= n <= _HIGHEST_N_PERIODS and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        elif not 0.0 < d2 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D2_IS_BETWEEN_0_AND_1)

        lowest_distance = _LOWEST_DISTANCE_FROM_CREST_AND_LOWEST_POINT
        if not lowest_distance <= abs(d) <= 0.5 * math.pi - lowest_distance:
            return ParamTupleValidity.new_invalid(conditions.FIRST_ROOT_LIES_BETWEEN_CREST_AND_LOWEST_POINT)

        params = (q1, n, d, d2)
        _, upper_bound = self.interval_bounds(*params)
        if not self.parametrized_fun(upper_bound, 0.0, *params) < 0.0:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NEGATIVE_AT_UPPER_BOUND)

        # checking the first lowest point is enough, because the function has the period pi
        value_at_lowest_point = self.parametrized_fun(0.5 * math.pi, 0.0, *params)
        if not value_at_lowest_point <= -LOWEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.VALUES_AT_LOWEST_POINTS_ARE_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"q1": 0.5, "n": 0.0, "d": 0.5, "d2": 0.5}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"q1": 0.5, "n": 0.0, "d": 0.5, "d2": 0.5}, x=0.75, c=0.25, expected=0.0),
        FormulaTestCase.value(
            params={"q1": 0.5, "n": 0.0, "d": -0.5, "d2": 0.5}, x=0.5 * math.pi - 0.5, c=0.0, expected=0.0
        ),
        # theta_3(0, exp(-pi)) = pi^(1/4)/Gamma(3/4), and theta_3(pi/4, exp(-pi)) = 1 - 2*exp(-4*pi) + ...
        FormulaTestCase.value(
            params={"q1": -math.expm1(-math.pi), "n": 0.0, "d": 0.25 * math.pi, "d2": 0.5},
            x=0.0,
            c=0.0,
            expected=math.pi**0.25 / math.gamma(0.75) - 1.0 + 2.0 * math.exp(-4.0 * math.pi),
            rtol=1e-14,
        ),
        # at the lowest point pi/2, for q = 2^-10: (1 - 2*q + 2*q^4 - ...) - (1 - 2*q^4 + ...)
        FormulaTestCase.value(
            params={"q1": 1.0 - 2.0**-10, "n": 0.0, "d": 0.25 * math.pi, "d2": 0.5},
            x=0.5 * math.pi,
            c=0.0,
            expected=-(2.0**-9) + 2.0**-38,
            rtol=1e-14,
        ),
        # for q close to 1, only the nearest peak counts: with L = -log(q), theta_3(x, q) = sqrt(pi/L)*exp(-x^2/L)
        FormulaTestCase.value(
            params={"q1": 2.0**-20, "n": 0.0, "d": 2.0**-10, "d2": 0.5},
            x=0.0,
            c=0.0,
            expected=-math.sqrt(math.pi / -math.log1p(-(2.0**-20))) * math.expm1(2.0**-20 / math.log1p(-(2.0**-20))),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"q1": 0.0, "n": 0.0, "d": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"q1": 1.0, "n": 0.0, "d": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": -1.0, "d": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.5, "d": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 2.0**37, "d": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 0.0, "d2": 0.5}),
        # the root closer than 2^-20 to the crest, then to the lowest point, with a negative and with a positive d
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 2.0**-21, "d2": 0.5}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": -(2.0**-21), "d2": 0.5}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 0.5 * math.pi - 2.0**-21, "d2": 0.5}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 1.75, "d2": 0.5}),  # the root past the lowest point
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": -1.75, "d2": 0.5}),  # the root left of the crest
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 0.5, "d2": 0.0}),  # the upper bound on a crest
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 0.5, "d2": 1.5}),  # another crest in the interval
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 1.0, "d": 1.0, "d2": 0.25}),  # f is positive at both bounds
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 1.0, "d": 1.0, "d2": 0.75}),
        # f would be about -10^-180 at its lowest points
        FormulaTestCase.invalid(params={"q1": 0.005, "n": 0.0, "d": -0.125, "d2": 0.5}),
        FormulaTestCase.interval_bounds(
            params={"q1": 0.5, "n": 2.0, "d": 0.5, "d2": 0.5}, expected=(0.0, 2.5 * math.pi)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class JacobiThetaFunction3Presentation(FormulaPresentation, formula=JacobiThetaFunction3):
    """This class declares what a reader sees of `JacobiThetaFunction3`."""

    param_presentations = (
        ParamPresentation(
            "q1",
            latex_symbol="q_1",
            meaning=r"$1 - q$, the distance of the nome $q$ to 1. The closer to 0, the narrower the peaks: their width "
            r"is about $\sqrt{\param{q1}}$.",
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
            r"below 0, $-\param{d}$ is the distance from the root to the lowest point at $\frac{\pi}{2}$.",
        ),
        ParamPresentation(
            "d2",
            latex_symbol="d_2",
            meaning=r"The distance from the last crest to the upper bound, in periods of length $\pi$. At "
            r"$\frac{1}{2}$, the interval ends at a lowest point.",
        ),
    )
    definitions = (
        (
            r"\fn{\vartheta_3}(\x)",
            r"1 + 2 \sum_{k=1}^{\infty} (1 - \param{q1})^{k^2} \cos(2 k \x)",
        ),
        (
            r"\tmp{r}",
            r"\begin{cases} \param{d} & \text{for}\: \param{d} > 0 \\ \frac{\pi}{2} + \param{d} & \text{for}\: "
            r"\param{d} < 0 \end{cases}",
        ),
    )
    expression = r"\fn{\vartheta_3}(\x - \c) - \fn{\vartheta_3}(\tmp{r})"
    interval = r"[0, (\param{n} + \param{d2}) \pi]"
    summary = (
        "The 3rd Jacobi theta function minus a level. This periodic function, which describes how heat spreads around "
        "a ring, has a parameter, the nome: it is nearly a cosine around the value 1 for a small nome, and a row of "
        "narrow peaks with extremely flat stretches between them for a nome close to 1. It is always positive, so it "
        "needs a level."
    )
    notes = (
        r"$\fn{\vartheta_3}$ has the period $\pi$. Its crests are the multiples of $\pi$, and its lowest points lie "
        r"halfway between them. At $\c = 0$, the roots lie at a distance $\tmp{r}$ on either side of each crest.",
        every_root_moves_by_c_note(),
        r"For a nome $q = 1 - \param{q1}$ above $e^{-\pi}$, the function is computed as a sum of Gaussian functions, "
        r"because the sum in the definition would need too many terms for a nome close to 1: with $L = -\ln(q)$, "
        r"$$\fn{\vartheta_3}(\x) = \sqrt{\frac{\pi}{L}} \sum_{k=-\infty}^{\infty} "
        r"\exp\left(-\frac{(\x - k \pi)^2}{L}\right).$$",
        r"With $s$ the distance of $\x - \c$ from the nearest crest, the formula writes each term of the difference of "
        r"the 2 values of $\fn{\vartheta_3}$ as a product with a factor that is 0 at $s = \tmp{r}$, so that $f$ keeps "
        r"full precision next to every root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
