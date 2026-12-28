"""This formula is a partial sum of Riemann's non-differentiable function, a sum of sines, rough at every scale."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class RiemannNonDifferentiableFunctionParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `RiemannNonDifferentiableFunction`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    D_IS_NOT_NEGATIVE_AND_BELOW_VALUE_AT_ONE_HALF = (
        r"$0 \le \param{d} < \fn{R}(\frac{1}{2}) = \sum_{j=0}^{\lfloor (\param{n} - 1)/2 \rfloor} "
        r"\frac{1}{(2 j + 1)^2}$, so that $f$ changes sign across the interval at $\c = 0$"
    )


class RiemannNonDifferentiableFunction(Formula):
    """`RiemannNonDifferentiableFunction` is ``R(x - c) - d`` on ``[-1/2, 1/2]``, a partial sum of Riemann's function.

    ``R(u) = sum(k = 1 … n) sin(k^2*pi*u)/k^2`` is the series that Riemann proposed as a continuous function that is
    nowhere differentiable, cut off after ``n`` terms. Hardy showed that the infinite series has no derivative at any
    irrational ``u``, and Gerver that it has one at the rationals whose numerator and denominator are both odd, such as
    1/3. The name "Riemann function" also names Thomae's function, so the formula takes the longer name.

    ``R`` is odd. Every partial sum up to ``n = 2^12``, the largest ``n`` of the recipes, is positive on ``(0, 1/2]``
    and largest at 1/2, where it is the sum of ``1/k^2`` over the odd ``k <= n``, which approaches ``pi^2/8``.

    So the interval runs from the minimum at -1/2 to the maximum at 1/2, and at ``d = 0`` it holds 1 root, at 0. A
    level ``d`` moves the root from 0 toward 1/2, away from the steep rise of ``R`` next to 0, to where ``R``
    oscillates and ``R - d`` can have several roots.

    - ``n`` is an integer of at least 1, the number of terms. Each evaluation sums them, so its cost grows with ``n``.
    - ``d`` is the level, at least 0 and below ``R(1/2)``, the value at the upper bound at ``c = 0``. ``(d, c)`` and
      ``(-d, -c)`` give mirror images of each other, so ``d`` stays at or above 0.

    ``c`` shifts x by ``c`` itself.

    f needs no tiny linear term: ``R - d`` has no plateau and does not underflow next to a root, so float64 makes f
    exactly 0 at isolated x-values at most.
    """

    number = (2, 16, 2)
    name = "Riemann non-differentiable function"
    stable_id = "wkfmxd5j"
    param_names = ("n", "d")
    param_conditions = (RiemannNonDifferentiableFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float) -> float:
        """Evaluate ``R(x - c) - d``."""
        u = x - c
        total = 0.0
        for k in range(1, int(n) + 1):
            # k*k is exact in int64, and k^2*u is exact at u = 1/2, so only the product with pi rounds there
            k_squared = float(k * k)
            total += math.sin(math.pi * (k_squared * u)) / k_squared
        return total - d

    def interval_bounds(self, n: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-1/2, 1/2]``."""
        return (-0.5, 0.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: one that sweeps ``n`` at ``d = 0``, and one that sweeps ``d`` at ``n = 2^10``.

        - The sweep of ``n``: the integers nearest to ``2^(0.1*i)``, from 1 to 2^12, a logarithmic grid, because each
          doubling of ``n`` adds terms whose frequencies span a further factor of 4. Each evaluation sums ``n`` terms,
          so the sweep ends where an evaluation costs 2^12 sines; the highest frequency there, 2^24, lies far below
          what bisection's 40 halvings of the interval resolve.
        - The sweep of ``d``: from 0.02 to 1.2 in steps of 0.02, at ``n = 2^10``, where an evaluation costs a quarter
          of the sines at the end of the sweep of ``n``. The sweep starts at 0.02 because ``d = 0`` is already in the
          sweep of ``n``, and it ends at 1.2, below ``R(1/2)``, which is about 1.2332 at ``n = 2^10``. The steps are
          small because the roots of ``R - d`` move irregularly as ``d`` grows.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 12.0, 0.1, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                ),
                summary=(
                    "From a plain sine to a very rough function, with 1 increasingly steep root. Test problems get "
                    "steadily harder toward the rough end."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("n", 10.0, 10.0, 1.0, ParamNotation.POW2), ParamAxis("d", 0.02, 1.2, 0.02)),
                summary=(
                    "The root moves from the steep rise at the center toward the upper bound. On the rough part in "
                    "between, there can be over 100 roots."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = RiemannNonDifferentiableFunctionParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)

        value_at_one_half = sum(1.0 / (k * k) for k in range(1, int(n) + 1, 2))
        if not 0.0 <= d < value_at_one_half:
            return ParamTupleValidity.new_invalid(conditions.D_IS_NOT_NEGATIVE_AND_BELOW_VALUE_AT_ONE_HALF)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 64.0, "d": 0.0}, x=0.0, c=0.0, expected=0.0),  # the root at 0
        FormulaTestCase.value(params={"n": 1.0, "d": 0.0}, x=0.5, c=0.0, expected=1.0),  # 1 term
        FormulaTestCase.value(
            params={"n": 2.0, "d": 0.0}, x=0.1, c=0.0, expected=math.sin(0.1 * math.pi) + math.sin(0.4 * math.pi) / 4.0
        ),
        FormulaTestCase.value(params={"n": 3.0, "d": 0.5}, x=0.5, c=0.0, expected=1.0 + 1.0 / 9.0 - 0.5),  # R(1/2)
        FormulaTestCase.value(params={"n": 64.0, "d": 0.0}, x=0.3, c=0.3, expected=0.0),  # c moves the root to x = c
        FormulaTestCase.invalid(params={"n": 0.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 4.0, "d": -0.1}),
        FormulaTestCase.invalid(params={"n": 3.0, "d": 1.12}),  # R(1/2) is 1 + 1/9, about 1.111
        FormulaTestCase.interval_bounds(params={"n": 4.0, "d": 0.0}, expected=(-0.5, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RiemannNonDifferentiableFunctionPresentation(FormulaPresentation, formula=RiemannNonDifferentiableFunction):
    """This class declares what a reader sees of `RiemannNonDifferentiableFunction`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of terms of the series."),
        ParamPresentation("d", latex_symbol="d", meaning="The level that the function subtracts from the sum."),
    )
    definitions = ((r"\fn{R}(\x)", r"\sum_{k=1}^{\param{n}} \frac{\sin(k^2 \pi \x)}{k^2}"),)
    expression = r"\fn{R}(\x - \c) - \param{d}"
    interval = r"\left[-\frac{1}{2}, \frac{1}{2}\right]"
    summary = (
        "A partial sum of Riemann's non-differentiable function: sines whose frequency grows as the square of the "
        "term's index, so that the function is rough at every scale down to its highest frequency, with 1 root "
        r"at $\x = \c$ at the level 0 and possibly several at a positive level."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
