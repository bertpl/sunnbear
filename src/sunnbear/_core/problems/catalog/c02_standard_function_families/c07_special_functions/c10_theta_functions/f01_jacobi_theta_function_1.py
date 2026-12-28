"""This formula is the 1st Jacobi theta function, ``theta_1(x - c, q)``, on an interval with 1 or more of its zeros."""

import math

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
from sunnbear._core.utils.math_functions import jacobi_theta_1

# At ``q = 0.99``, the function is about 10^106 times smaller next to its zeros than at its peaks; at ``q = 0.995``, it
# would be about 10^214 times smaller, and solvers that square a function value, or divide one function value by
# another, would fail in float64.
_HIGHEST_Q = 0.99
# `_HIGHEST_N_PERIODS` keeps x within the verified range of `jacobi_theta_1`.
_HIGHEST_N_PERIODS = 2.0**36


class JacobiThetaFunction1ParamConditions(ParamConditionsEnum):
    """`JacobiThetaFunction1ParamConditions` holds the conditions on the parameters of `JacobiThetaFunction1`."""

    Q_IS_IN_RANGE = (
        r"$0 < \param{q} \le 0.99$, because at a nome of 0.99, the function next to its roots is already "
        r"about $10^{106}$ times smaller than at its peaks, and at a nome much closer to 1, it would be so small that "
        r"solvers fail in float64"
    )
    N_IS_INTEGER_IN_RANGE = r"$\param{n}$ is an integer from 0 to $2^{36}$"
    DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING = (
        r"$0 < \param{d1} < \pi$ and $0 < \param{d2} < \pi$, so that no further root lies in the interval"
    )


class JacobiThetaFunction1(Formula):
    """`JacobiThetaFunction1` is ``theta_1(x - c, q)`` on ``[-d1, 2*n*pi + d2]``.

    ``theta_1(x, q) = 2*q^(1/4)*(sin(x) - q^2*sin(3*x) + q^6*sin(5*x) - ...)`` has the period ``2*pi``, and its zeros
    are the multiples of ``pi``.

    - ``q`` is the nome, above 0 and at most 0.99. For a small ``q``, the function is close to a sine. As ``q`` nears 1,
      the function becomes a row of narrow peaks, alternately up and down, with extremely flat stretches between them.
    - ``n`` is the number of periods between the first and the last root, an integer from 0 to 2^36, so the interval
      holds ``2*n + 1`` roots.
    - ``d1`` is the distance from the first root, at 0, to the lower bound, and ``d2`` is the distance from the last
      root to the upper bound. Both are below ``pi``, so that no further root lies in the interval.

    The zeros lie in the middle of the flat stretches. At such a zero, the slope is tiny but not 0, and the absolute
    value of the function grows exponentially with the distance from the zero.

    ``c`` shifts x, so the roots lie at the multiples of ``pi``, plus ``c``.

    References:
        - NIST Digital Library of Mathematical Functions, §20.2. https://dlmf.nist.gov/20.2
    """

    number = (2, 7, 10, 1)
    name = "Jacobi theta function 1"
    stable_id = "ljkw7174"
    param_names = ("q", "n", "d1", "d2")
    param_conditions = (JacobiThetaFunction1ParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, q: float, n: float, d1: float, d2: float) -> float:
        """Evaluate ``theta_1(x - c, q)``."""
        return jacobi_theta_1(x - c, q)

    def interval_bounds(self, q: float, n: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-d1, 2*n*pi + d2]``."""
        return (-d1, 2.0 * n * math.pi + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes, 1 for each combination of 1 root or many roots with wide or narrow peaks.

        - 1 root: ``n = 0``, with ``d1`` and ``d2`` from 1/4 to 3.
        - Many roots: ``n`` from 1 to 2^30, because the test problems hardly get harder above about 2^30.
        - Wide peaks: ``q`` from 0.1 to 0.8, where the difficulty hardly changes.
        - Narrow peaks: ``q`` from 0.9 to 0.99, in finer steps and with more test problems, because the difficulty rises
          fast there.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q", 0.1, 0.8, 0.1),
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
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q", 0.9, 0.99, 0.005),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.25, 3.0, 0.25),
                    ParamAxis("d2", 0.25, 3.0, 0.25),
                ),
                n_tuples=170,
                summary=(
                    "The interval holds 1 root, in the flat stretch between 2 narrow peaks. The narrower the peaks, "
                    "the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q", 0.1, 0.8, 0.1),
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
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q", 0.9, 0.99, 0.005),
                    ParamAxis("n", 0.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.5, 2.5, 0.5),
                    ParamAxis("d2", 0.5, 2.5, 0.5),
                ),
                n_tuples=80,
                summary=(
                    "The interval holds from a few to an extremely large number of roots, in the flat stretches "
                    "between narrow peaks. These are the hardest test problems of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, q: float, n: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = JacobiThetaFunction1ParamConditions
        if not 0.0 < q <= _HIGHEST_Q:
            return ParamTupleValidity.new_invalid(conditions.Q_IS_IN_RANGE)
        elif not (0.0 <= n <= _HIGHEST_N_PERIODS and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        elif not (0.0 < d1 < math.pi and 0.0 < d2 < math.pi):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"q": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"q": 0.5, "n": 0.0, "d1": 1.0, "d2": 1.0}, x=0.25, c=0.25, expected=0.0),
        # theta_1(pi/2, exp(-pi)) = theta_2(0, exp(-pi)) = (pi/2)^(1/4)/Gamma(3/4)
        FormulaTestCase.value(
            params={"q": math.exp(-math.pi), "n": 0.0, "d1": 1.0, "d2": 2.0},
            x=0.5 * math.pi,
            c=0.0,
            expected=(0.5 * math.pi) ** 0.25 / math.gamma(0.75),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"q": 0.0, "n": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q": 0.995, "n": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q": 0.5, "n": -1.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q": 0.5, "n": 0.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q": 0.5, "n": 2.0**37, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q": 0.5, "n": 0.0, "d1": 0.0, "d2": 1.0}),  # the root lies on a bound
        FormulaTestCase.invalid(
            params={"q": 0.5, "n": 0.0, "d1": 3.25, "d2": 1.0}
        ),  # another root lies in the interval
        FormulaTestCase.invalid(params={"q": 0.5, "n": 0.0, "d1": 1.0, "d2": 3.25}),
        FormulaTestCase.interval_bounds(
            params={"q": 0.5, "n": 2.0, "d1": 1.0, "d2": 0.5}, expected=(-1.0, 4.0 * math.pi + 0.5)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class JacobiThetaFunction1Presentation(FormulaPresentation, formula=JacobiThetaFunction1):
    """This class declares what a reader sees of `JacobiThetaFunction1`."""

    param_presentations = (
        ParamPresentation("q", latex_symbol="q", meaning="The nome. The closer to 1, the narrower the peaks."),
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
            r"2 \sum_{k=0}^{\infty} (-1)^k \param{q}^{\left(k + \frac{1}{2}\right)^2} \sin\left((2 k + 1) \x\right)",
        ),
    )
    expression = r"\fn{\vartheta_1}(\x - \c)"
    interval = r"[-\param{d1}, 2 \pi \param{n} + \param{d2}]"
    summary = (
        "The 1st Jacobi theta function, a periodic function with a parameter, the nome: close to a sine for a small "
        "nome, and a row of narrow peaks, alternately up and down, for a nome close to 1. The roots lie halfway "
        "between the peaks, in flat stretches if the peaks are narrow."
    )
    notes = (
        r"The zeros of $\fn{\vartheta_1}$ are the multiples of $\pi$.",
        r"For a nome above $e^{-\pi}$, the function is computed as a sum of Gaussian functions, because the terms of "
        r"the sum in the definition would cancel for a nome close to 1: with $L = -\ln(\param{q})$, "
        r"$$\fn{\vartheta_1}(\x) = \sqrt{\frac{\pi}{L}} \sum_{k=-\infty}^{\infty} (-1)^k "
        r"\exp\left(-\frac{\left(\x - \left(k + \frac{1}{2}\right) \pi\right)^2}{L}\right).$$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
