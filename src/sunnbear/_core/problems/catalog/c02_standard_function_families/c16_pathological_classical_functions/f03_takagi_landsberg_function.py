"""This formula is a partial sum of the Takagi-Landsberg function, a sum of triangle waves, rough at every scale."""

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
    ParamTable,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class TakagiLandsbergFunctionParamConditions(ParamConditionsEnum):
    """`TakagiLandsbergFunctionParamConditions` holds the conditions on the parameters of `TakagiLandsbergFunction`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    R_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{r}$ is an integer of at least 2"
    ALPHA_IS_POSITIVE = r"$\param{alpha} > 0$"
    D_IS_BETWEEN_0_AND_ONE_HALF = (
        r"$0 < \param{d} < \frac{1}{2}$, so that $f$ changes sign across the interval at $\c = 0$, since "
        r"$\fn{T}(0) = 0$ and $\fn{T}(\frac{1}{2}) \ge \frac{1}{2}$"
    )


class TakagiLandsbergFunction(Formula):
    """`TakagiLandsbergFunction` is ``T(x - c) - d`` on ``[0, 1/2]``, a partial sum of the Takagi-Landsberg function.

    ``T(u) = sum(k = 0 … n-1) r^(-alpha*k)*s(r^k*u)``, with ``s`` the distance to the nearest integer, is the
    Takagi-Landsberg function in base ``r``, cut off after ``n`` terms: triangle waves whose frequency grows by the
    factor ``r`` from each term to the next, with the weights ``r^(-alpha*k)``.

    At ``alpha = 1``, the infinite series is nowhere differentiable in every base. It is Hölder continuous of every
    order below 1, but not Lipschitz: its increments over a distance ``h`` are bounded by a multiple of
    ``h*log(1/h)``, not of ``h``. In base 2, ``alpha`` sets the smoothness on either side of 1:

    - for ``alpha < 1``, the series is nowhere differentiable, and ``alpha`` is its Hölder exponent;
    - for ``alpha > 1``, it is Lipschitz, so differentiable almost everywhere;
    - at ``alpha = 2``, it is the parabola ``2*u*(1 - u)`` on ``[0, 1]``.

    For a base other than 2, the references below cover only ``alpha = 1``, the only ``alpha`` that `recipes` uses in
    such a base.

    ``T`` is even and 1-periodic, with its minimum 0 at the integers, so the interval holds half a period, from the
    minimum at 0 to 1/2; the other half is its mirror image. ``T(1/2)`` is 1/2 for an even ``r``, because every term
    after the first is 0 there, and at least 1/2 for an odd ``r``, because every term is positive there.

    At ``alpha = 1``, the series reaches its maximum ``r/(2r - 2)`` only at 1/2 for an odd ``r``. For an even ``r``, it
    reaches its maximum ``r^2/(2r^2 - 2)``, which is 2/3 in base 2, on a Cantor set.

    - ``n`` is an integer of at least 1, the number of terms.
    - ``r`` is an integer of at least 2, the base. Its symbol is not ``b``, which names only an interval bound.
    - ``alpha`` is positive.
    - ``d`` is the level, between 0 and 1/2, so that f is negative at the lower bound and positive at the upper bound
      at ``c = 0``.

    ``c`` shifts x by ``c`` itself.

    f needs no tiny linear term: ``T`` does not underflow, and a partial sum at ``alpha = 1`` has flat pieces where the
    slopes of its terms cancel, but no level of the recipes equals the value of a flat piece. Float64 then makes f
    exactly 0 at isolated x-values at most.

    References:
        - Allaart, P. C. and Kawamura, K. (2011/2012). The Takagi function: a survey. Real Analysis Exchange 37(1),
          1-54. Its section 7.1 gives the series at ``alpha = 1`` in every base, van der Waerden's function among
          them, with their nowhere differentiability and their increments, and their maxima by Baba's theorem; its
          section 7.2, the series in base 2 for other ``alpha``, with Kôno's theorem on their differentiability; its
          section 8.3.2, the parabola; and its section 6, the level sets of the blancmange curve (the series in base 2
          at ``alpha = 1``).
          https://doi.org/10.14321/realanalexch.37.1.0001
    """

    number = (2, 16, 3)
    name = "Takagi-Landsberg function"
    stable_id = "kyeq8xtg"
    param_names = ("n", "r", "alpha", "d")
    param_conditions = (TakagiLandsbergFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, alpha: float, d: float) -> float:
        """Evaluate ``T(x - c) - d``."""
        u = x - c
        weight_ratio = r ** (-alpha)
        total = 0.0
        weight = 1.0
        frequency = 1.0
        for _ in range(int(n)):
            t = frequency * u
            total += weight * abs(t - math.floor(t + 0.5))
            weight *= weight_ratio
            frequency *= r
        return total - d

    def interval_bounds(self, n: float, r: float, alpha: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, 1/2]``."""
        return (0.0, 0.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the sweeps of ``d`` and of ``r`` at ``alpha = 1``, and a spread subset in base 2.

        - The sweep of ``d``: from 10^-2 to 10^-0.35, about 0.45, by factors of 10^0.05, at ``n = 41``, ``r = 2`` and
          ``alpha = 1``, the classical Takagi function as far as bisection's 40 halvings of the interval resolve it.

          - The 41st term's frequency, 2^40, is the highest that those halvings resolve.
          - The grid is logarithmic, because the levels span more than a decade.
          - It starts at 10^-2 because a smaller level puts the root closer to the minimum at the lower bound, which
            narrows the c-range; it ends close below ``T(1/2) = 1/2``.
        - The sweep of ``r``: the bases from 2 to 20, which include van der Waerden's base 10, at ``alpha = 1`` and
          ``d = 10^-0.5``. Each base takes the largest ``n`` whose highest frequency, ``r^(n - 1)``, is at most 2^40. A
          grid cannot tie ``n`` to ``r``, so the recipe is a table. Its level is an irrational value, so that no root
          lies at an x-value where every term after some index is 0, such as 0.3 in base 10.
        - The subset: 875 triples of ``n`` from 1 to 41, ``alpha`` from 1/2 to 2 in steps of 0.025, and ``d`` on the
          grid of the sweep of ``d``, in base 2, so that the subset holds every number of terms at every rate of decay
          and level.

          - The subset's ``alpha`` ends at 2, where the series in base 2 is the parabola ``2*u*(1 - u)`` on ``[0, 1]``.
          - ``alpha`` starts at 1/2, because at 1/4 calibration finds no valid c-range for a small level with many
            terms.
        """
        # the table builds the level as a POW10 axis would, so that its row at r = 2 equals a tuple of the sweep of d
        level = ParamNotation.POW10.build_value_from_argument(-0.5)
        rows_of_the_sweep_of_r = []
        for r in range(2, 21):
            # the loop finds the largest n whose highest frequency, r^(n - 1), is at most 2^40, in exact integer
            # arithmetic
            n = 1
            while r**n <= 2**40:
                n += 1
            rows_of_the_sweep_of_r.append((float(n), float(r), 1.0, level))
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 41.0, 41.0, 1.0),
                    ParamAxis("r", 2.0, 2.0, 1.0),
                    ParamAxis("alpha", 1.0, 1.0, 1.0),
                    ParamAxis("d", -2.0, -0.35, 0.05, ParamNotation.POW10),
                ),
                summary=(
                    "The Takagi function, also known as the blancmange curve, minus a level that ranges from low to "
                    "high. The difficulty varies irregularly with the level."
                ),
            ),
            ParamTable(
                names=("n", "r", "alpha", "d"),
                rows=tuple(rows_of_the_sweep_of_r),
                summary=(
                    "From the Takagi function, whose frequency doubles from each term to the next, to counterparts "
                    "whose frequency grows faster, van der Waerden's function among them. The difficulty varies "
                    "irregularly with the growth factor."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 41.0, 1.0),
                    ParamAxis("r", 2.0, 2.0, 1.0),
                    ParamAxis("alpha", 0.5, 2.0, 0.025),
                    ParamAxis("d", -2.0, -0.35, 0.05, ParamNotation.POW10),
                ),
                n_tuples=875,
                summary=(
                    "From a straight line and smooth curves to functions rougher than the Takagi function. The rougher "
                    "the function, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, r: float, alpha: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = TakagiLandsbergFunctionParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)
        elif not (r >= 2.0 and r == math.floor(r)):
            return ParamTupleValidity.new_invalid(conditions.R_IS_INTEGER_OF_AT_LEAST_2)
        elif not alpha > 0.0:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_POSITIVE)
        elif not 0.0 < d < 0.5:
            return ParamTupleValidity.new_invalid(conditions.D_IS_BETWEEN_0_AND_ONE_HALF)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "r": 2.0, "alpha": 1.0, "d": 0.25}, x=0.1, c=0.0, expected=-0.15),
        # the blancmange curve at 1/4, where every term after the 2nd is 0: 1/4 + (1/2)*(1/2)
        FormulaTestCase.value(params={"n": 8.0, "r": 2.0, "alpha": 1.0, "d": 0.25}, x=0.25, c=0.0, expected=0.25),
        FormulaTestCase.value(  # 2 terms in base 3: 0.1 + 3^-0.5*0.3
            params={"n": 2.0, "r": 3.0, "alpha": 0.5, "d": 0.1}, x=0.1, c=0.0, expected=0.3 / math.sqrt(3.0)
        ),
        FormulaTestCase.value(  # the parabola 2*u*(1 - u) at u = 1/4, minus d
            params={"n": 41.0, "r": 2.0, "alpha": 2.0, "d": 0.25}, x=0.25, c=0.0, expected=0.125
        ),
        FormulaTestCase.value(  # c moves the function: x - c = 1/4
            params={"n": 8.0, "r": 2.0, "alpha": 1.0, "d": 0.25}, x=0.375, c=0.125, expected=0.25
        ),
        FormulaTestCase.invalid(params={"n": 0.0, "r": 2.0, "alpha": 1.0, "d": 0.25}),
        FormulaTestCase.invalid(params={"n": 1.5, "r": 2.0, "alpha": 1.0, "d": 0.25}),
        FormulaTestCase.invalid(params={"n": 4.0, "r": 1.0, "alpha": 1.0, "d": 0.25}),
        FormulaTestCase.invalid(params={"n": 4.0, "r": 2.5, "alpha": 1.0, "d": 0.25}),
        FormulaTestCase.invalid(params={"n": 4.0, "r": 2.0, "alpha": 0.0, "d": 0.25}),
        FormulaTestCase.invalid(params={"n": 4.0, "r": 2.0, "alpha": 1.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 4.0, "r": 2.0, "alpha": 1.0, "d": 0.5}),
        FormulaTestCase.interval_bounds(params={"n": 4.0, "r": 2.0, "alpha": 1.0, "d": 0.25}, expected=(0.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class TakagiLandsbergFunctionPresentation(FormulaPresentation, formula=TakagiLandsbergFunction):
    """This class declares what a reader sees of `TakagiLandsbergFunction`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of terms of the series."),
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning="The base: the factor by which the frequency grows from each term to the next.",
        ),
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=(
                r"The exponent that sets how fast the weights $\param{r}^{-\param{alpha} k}$ decay; in base 2 and for "
                r"$\param{alpha} < 1$, it is the Hölder exponent of the infinite series."
            ),
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The level that the function subtracts from the sum."),
    )
    definitions = (
        (r"\fn{s}(\x)", r"\left|\x - \left\lfloor \x + \frac{1}{2} \right\rfloor\right|"),
        (r"\fn{T}(\x)", r"\sum_{k=0}^{\param{n} - 1} \param{r}^{-\param{alpha} k} \fn{s}(\param{r}^k \x)"),
    )
    expression = r"\fn{T}(\x - \c) - \param{d}"
    interval = r"\left[0, \frac{1}{2}\right]"
    summary = (
        "A partial sum of the Takagi-Landsberg function: triangle waves whose frequency grows by the factor "
        r"$\param{r}$ from each term to the next, so that for $\param{alpha} \le 1$ the function is rough at every "
        "scale down to its highest frequency."
    )
    notes = (
        (
            r"At $\param{r} = 2$, $\param{alpha} = 1$ the series is the blancmange curve, at $\param{r} = 10$, "
            r"$\param{alpha} = 1$ van der Waerden's function, and at $\param{r} = 2$, $\param{alpha} = 2$ the "
            r"parabola $2 \x (1 - \x)$ on $[0, 1]$."
        ),
        (
            r"At $\param{r} = 2$, $\param{alpha} = 1$, the series reaches its maximum, $\frac{2}{3}$, on a Cantor "
            r"set, and the set of x-values at which it takes a given lower value can be finite, countably infinite "
            r"or uncountable, so a level $\param{d}$ can meet the function at many x-values of the interval."
        ),
        (
            r"The sweep of $\param{r}$ fixes the level at $\param{d} = 10^{-0.5}$, an irrational value, so that no "
            r"root lies at an x-value where every term after some index is 0, such as 0.3 in base 10."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
