"""This formula is the 1st Jacobi theta function, ``theta_1(x - c, 1 - q1)``, on an interval with 1 or more roots."""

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
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE, jacobi_theta_1, tiny_linear_term

# `_HIGHEST_N_PERIODS` keeps x within the verified range of `jacobi_theta_1`.
_HIGHEST_N_PERIODS = 2.0**36


class JacobiThetaFunction1ParamConditions(ParamConditionsEnum):
    """`JacobiThetaFunction1ParamConditions` holds the conditions on the parameters of `JacobiThetaFunction1`."""

    Q1_IS_BETWEEN_0_AND_1 = r"$0 < \param{q1} < 1$, because the nome $1 - \param{q1}$ lies between 0 and 1"
    N_IS_INTEGER_IN_RANGE = r"$\param{n}$ is an integer from 0 to $2^{36}$"
    DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING = (
        r"$0 < \param{d1} < \pi$ and $0 < \param{d2} < \pi$, so that no further root lies in the interval"
    )


class JacobiThetaFunction1(Formula):
    """`JacobiThetaFunction1` is ``theta_1(x - c, 1 - q1)`` plus a tiny multiple of ``sin(x - c)``.

    The interval is ``[-d1, 2*n*pi + d2]``.

    ``theta_1(x, q) = 2*q^(1/4)*(sin(x) - q^2*sin(3*x) + q^6*sin(5*x) - ...)`` has the period ``2*pi``, and its zeros
    are the multiples of ``pi``.

    - ``q1`` is the distance of the nome ``q`` to 1, between 0 and 1. The formula takes ``q1``, not ``q``, because a
      float64 cannot hold a ``q`` that is closer to 1 than about 1e-16.

      For a ``q1`` close to 1, the function is close to a sine. As ``q1`` nears 0, the function becomes a row of narrow
      peaks, alternately up and down, with extremely flat stretches between them.
    - ``n`` is the number of periods between the first and the last root, an integer from 0 to 2^36, so the interval
      holds ``2*n + 1`` roots.
    - ``d1`` is the distance from the first root, at 0, to the lower bound, and ``d2`` is the distance from the last
      root to the upper bound. Both are below ``pi``, so that no further root lies in the interval.

    The zeros lie in the middle of the flat stretches. At such a zero, the slope is tiny but not 0, and the absolute
    value of the function grows exponentially with the distance from the zero.

    For a ``q1`` below about 0.003, ``theta_1`` underflows to 0 on a band around each zero. `tiny_linear_term` keeps the
    function from being exactly 0 there. Its argument is ``sin(x - c)``, not ``x - c``, because the sine has the same
    zeros as ``theta_1(x - c)``, and changes sign there in the same direction.

    ``c`` shifts x, so the roots lie at the multiples of ``pi``, plus ``c``.

    References:
        - NIST Digital Library of Mathematical Functions, §20.2. https://dlmf.nist.gov/20.2
    """

    number = (2, 7, 10, 1)
    name = "Jacobi theta function 1"
    stable_id = "ljkw7174"
    param_names = ("q1", "n", "d1", "d2")
    param_conditions = (JacobiThetaFunction1ParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, q1: float, n: float, d1: float, d2: float) -> float:
        """Evaluate ``theta_1(x - c, 1 - q1)``, plus the tiny linear term."""
        u = x - c
        return jacobi_theta_1(u, q1) + tiny_linear_term(math.sin(u))

    def interval_bounds(self, q1: float, n: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-d1, 2*n*pi + d2]``."""
        return (-d1, 2.0 * n * math.pi + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes, 1 for each combination of 1 root or many roots with wide or narrow peaks.

        - 1 root: ``n = 0``, with ``d1`` and ``d2`` from 1/4 to 3.
        - Many roots: ``n`` from 1 to 2^30, because the test problems hardly get harder above about 2^30.
        - Wide peaks: ``q1`` from 0.2 to 0.9, where the difficulty hardly changes.
        - Narrow peaks: ``q1`` from 10^-7 to 0.1. As ``q1`` nears 0, the difficulty rises until ``q1`` is about 0.005.
          For a smaller ``q1``, the difficulty falls, because only the tiny linear term is left on an ever wider band
          around each root. The difficulty levels off at a ``q1`` of about 10^-7.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("q1", 0.2, 0.9, 0.1),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.25, 3.0, 0.25),
                    ParamAxis("d2", 0.25, 3.0, 0.25),
                ),
                n_tuples=50,
                summary=(
                    "The interval holds 1 root, between 2 peaks. The peaks are as wide as those of a sine for the "
                    "smallest nomes, and clearly narrower for the largest."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q1", -7.0, -1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.25, 3.0, 0.25),
                    ParamAxis("d2", 0.25, 3.0, 0.25),
                ),
                n_tuples=170,
                summary=(
                    "The interval holds 1 root, in the flat stretch between 2 narrow peaks. The narrower the "
                    "peaks, the harder the test problems, but for extremely narrow peaks, the test problems get easier "
                    "again, until the difficulty levels off."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q1", 0.2, 0.9, 0.1),
                    ParamAxis("n", 0.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.5, 2.5, 0.5),
                    ParamAxis("d2", 0.5, 2.5, 0.5),
                ),
                n_tuples=50,
                summary=(
                    "The interval holds from a few to an extremely large number of roots, between peaks. The "
                    "peaks are as wide as those of a sine for the smallest nomes, and clearly narrower for the largest."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q1", -7.0, -1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("n", 0.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.5, 2.5, 0.5),
                    ParamAxis("d2", 0.5, 2.5, 0.5),
                ),
                n_tuples=80,
                summary=(
                    "The interval holds from a few to an extremely large number of roots, in the flat stretches "
                    "between narrow peaks. Among these test problems are the hardest of this formula. For extremely "
                    "narrow peaks, the test problems get easier again, until the difficulty levels off."
                ),
            ),
        )

    def check_param_tuple_validity(self, q1: float, n: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = JacobiThetaFunction1ParamConditions
        if not 0.0 < q1 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.Q1_IS_BETWEEN_0_AND_1)
        elif not (0.0 <= n <= _HIGHEST_N_PERIODS and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        elif not (0.0 < d1 < math.pi and 0.0 < d2 < math.pi):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"q1": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"q1": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0}, x=0.25, c=0.25, expected=0.0),
        # theta_1(pi/2, exp(-pi)) = theta_2(0, exp(-pi)) = (pi/2)^(1/4)/Gamma(3/4)
        FormulaTestCase.value(
            params={"q1": -math.expm1(-math.pi), "n": 0.0, "d1": 1.0, "d2": 2.0},
            x=0.5 * math.pi,
            c=0.0,
            expected=(0.5 * math.pi) ** 0.25 / math.gamma(0.75),
            rtol=1e-14,
        ),
        # theta_1 underflows to 0 this close to its zero, so only the tiny linear term is left
        FormulaTestCase.value(
            params={"q1": 1e-4, "n": 0.0, "d1": 1.0, "d2": 1.0},
            x=0.5,
            c=0.0,
            expected=TINY_LINEAR_TERM_SLOPE * math.sin(0.5),
            atol=0.0,
        ),
        FormulaTestCase.invalid(params={"q1": 0.0, "n": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 1.0, "n": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": -1.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 2.0**37, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d1": 0.0, "d2": 1.0}),  # the root lies on a bound
        FormulaTestCase.invalid(
            params={"q1": 0.5, "n": 0.0, "d1": 3.25, "d2": 1.0}
        ),  # another root lies in the interval
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d1": 1.0, "d2": 3.25}),
        FormulaTestCase.interval_bounds(
            params={"q1": 0.5, "n": 2.0, "d1": 1.0, "d2": 0.5}, expected=(-1.0, 4.0 * math.pi + 0.5)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class JacobiThetaFunction1Presentation(FormulaPresentation, formula=JacobiThetaFunction1):
    """This class declares what a reader sees of `JacobiThetaFunction1`."""

    param_presentations = (
        ParamPresentation(
            "q1",
            latex_symbol="q_1",
            meaning="The distance of the nome to 1. The closer to 0, the narrower the peaks.",
        ),
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=r"The number of periods between the first and the last root. The interval holds $2 \param{n} + 1$ "
            "roots.",
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the first root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the last root to the upper bound."),
    )
    definitions = (
        (
            r"\fn{\vartheta_1}(\x)",
            r"2 \sum_{k=0}^{\infty} (-1)^k (1 - \param{q1})^{\left(k + \frac{1}{2}\right)^2} \sin\left((2 k + 1) "
            r"\x\right)",
        ),
    )
    expression = r"\fn{\vartheta_1}(\x - \c) + \tinylinearterm{\sin(\x - \c)}"
    interval = r"[-\param{d1}, 2 \pi \param{n} + \param{d2}]"
    summary = (
        "The 1st Jacobi theta function, a periodic function with a parameter, the nome: close to a sine for a small "
        "nome, and a row of narrow peaks, alternately up and down, for a nome close to 1. The roots lie halfway "
        "between the peaks, in flat stretches if the peaks are narrow."
    )
    notes = (
        r"The zeros of $\fn{\vartheta_1}$ are the multiples of $\pi$, and so are those of the sine, which changes sign "
        r"in the same direction.",
        r"For a $\param{q1}$ below about 0.003, $\fn{\vartheta_1}$ underflows to 0 around each of its zeros, so the "
        r"function is $\tinylinearterm{\sin(\x - \c)}$ alone there.",
        r"For a nome above $e^{-\pi}$, the function is computed as a sum of Gaussian functions, because the terms of "
        r"the sum in the definition would cancel for a nome close to 1: with $L = -\ln(1 - \param{q1})$, "
        r"$$\fn{\vartheta_1}(\x) = \sqrt{\frac{\pi}{L}} \sum_{k=-\infty}^{\infty} (-1)^k "
        r"\exp\left(-\frac{\left(\x - \left(k + \frac{1}{2}\right) \pi\right)^2}{L}\right).$$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
