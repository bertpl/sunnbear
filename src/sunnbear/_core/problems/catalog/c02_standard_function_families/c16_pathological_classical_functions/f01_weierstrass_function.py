"""This formula is a partial sum of the Weierstrass function in base 3, a sum of cosines, rough at every scale."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class WeierstrassFunctionParamConditions(ParamConditionsEnum):
    """`WeierstrassFunctionParamConditions` holds the conditions on the parameters of `WeierstrassFunction`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    ALPHA_IS_POSITIVE = r"$\param{alpha} > 0$"


class WeierstrassFunction(Formula):
    """`WeierstrassFunction` is ``W(x - c)`` on ``[0, 1]``, with ``W(u) = sum(k = 0 … n-1) 3^(-alpha*k)*cos(3^k*pi*u)``.

    ``W`` is Weierstrass's series in Hardy's form ``sum a^k*cos(b^k*pi*u)``, with the base ``b = 3`` and the weight
    ``a = 3^(-alpha)``, cut off after ``n`` terms. ``alpha`` is the Hölder exponent of the infinite series: for
    ``alpha <= 1``, that is ``a*b >= 1``, the series is nowhere differentiable, as Hardy showed, and for
    ``alpha > 1`` it is differentiable.

    The base is odd, so ``W(1 - u) = -W(u)``: the interval runs from the maximum ``W(0)`` to the minimum ``W(1)``, and
    holds an odd number of roots, 1 of them at 1/2. Other odd bases make the test problem about as hard for a solver,
    and the smallest odd base fits the most terms before the highest frequency exceeds what bisection's 40 halvings of
    the interval resolve.

    - ``n`` is an integer of at least 1, the number of terms.
    - ``alpha`` is positive.

    ``c`` shifts x by ``c`` itself.
    """

    number = (2, 16, 1)
    name = "Weierstrass function"
    stable_id = "f17lr33z"
    param_names = ("n", "alpha")
    param_conditions = (WeierstrassFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, alpha: float) -> float:
        """Evaluate ``W(x - c)``."""
        u = x - c
        weight_ratio = 3.0 ** (-alpha)
        total = 0.0
        weight = 1.0
        frequency = 1.0
        for _ in range(int(n)):
            total += weight * math.cos(math.pi * (frequency * u))
            weight *= weight_ratio
            frequency *= 3.0
        return total

    def interval_bounds(self, n: float, alpha: float) -> tuple[float, float]:
        """Return the interval ``[0, 1]``."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the sweeps of ``n`` at ``alpha = 1`` and of ``alpha`` at ``n = 26``, and a spread subset.

        - The sweep of ``n``: from 1 to 26, at ``alpha = 1``, the boundary case of Hardy's condition. There, every term
          adds the same slope at the root 1/2, with alternating signs, so at an even ``n`` the slope at 1/2 is 0 and
          the root is triple.
        - The sweep of ``alpha``: from 0.025 to 1.5, at ``n = 26``, through the boundary case to a sum that is
          differentiable, whose terms decay so fast that it behaves almost like its first cosine. The 26th term's
          frequency, ``3^25``, is about ``2^39.6``, the highest that bisection's 40 halvings of the interval resolve, so
          ``n = 26`` is the series as far as those halvings resolve it; more terms leave a solver's evaluations as they
          are.
        - The subset: 375 pairs of ``n`` from 1 to 26 and ``alpha`` from 0.025 to 1.5, the ranges of the 2 sweeps, so
          that the subset holds every number of terms at every rate of decay.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("n", 1.0, 26.0, 1.0), ParamAxis("alpha", 1.0, 1.0, 1.0)),
                summary=(
                    "From a single cosine to a rough function, always with exactly 1 root. With an even number of "
                    "terms, that root is a triple root, which makes the test problems harder."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("n", 26.0, 26.0, 1.0), ParamAxis("alpha", 0.025, 1.5, 0.025)),
                summary=(
                    "From an extremely rough function with very many roots to nearly a plain cosine with 1 root. The "
                    "rough functions are much harder than the smooth ones."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("n", 1.0, 26.0, 1.0), ParamAxis("alpha", 0.025, 1.5, 0.025)),
                n_tuples=375,
                summary=(
                    "From a single cosine to a sum of many terms, at every degree of roughness. Adding terms makes the "
                    "rough functions much harder, but hardly changes the smooth ones."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, alpha: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = WeierstrassFunctionParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)
        elif not alpha > 0.0:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # W(0) is the sum of the weights, 3^(-k/2) for k from 0 to 25
        FormulaTestCase.value(
            params={"n": 26.0, "alpha": 0.5}, x=0.0, c=0.0, expected=(1.0 - 3.0**-13) / (1.0 - 3.0**-0.5)
        ),
        FormulaTestCase.value(params={"n": 8.0, "alpha": 0.5}, x=0.5, c=0.0, expected=0.0, atol=1e-12),  # the root
        FormulaTestCase.value(params={"n": 1.0, "alpha": 0.5}, x=0.25, c=0.0, expected=math.cos(0.25 * math.pi)),
        FormulaTestCase.value(
            params={"n": 2.0, "alpha": 1.0},
            x=0.1,
            c=0.0,
            expected=math.cos(0.1 * math.pi) + math.cos(0.3 * math.pi) / 3.0,
        ),
        FormulaTestCase.value(params={"n": 8.0, "alpha": 0.5}, x=0.7, c=0.2, expected=0.0, atol=1e-12),  # c moves it
        FormulaTestCase.invalid(params={"n": 0.0, "alpha": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.5, "alpha": 0.5}),
        FormulaTestCase.invalid(params={"n": 4.0, "alpha": 0.0}),
        FormulaTestCase.interval_bounds(params={"n": 4.0, "alpha": 0.5}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class WeierstrassFunctionPresentation(FormulaPresentation, formula=WeierstrassFunction):
    """This class declares what a reader sees of `WeierstrassFunction`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of terms of the series."),
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=(
                r"The Hölder exponent of the infinite series, which sets how fast the weights "
                r"$3^{-\param{alpha} k}$ decay."
            ),
        ),
    )
    definitions = ((r"\fn{W}(\x)", r"\sum_{k=0}^{\param{n} - 1} 3^{-\param{alpha} k} \cos(3^k \pi \x)"),)
    expression = r"\fn{W}(\x - \c)"
    interval = "[0, 1]"
    summary = (
        r"A partial sum of the Weierstrass function: cosines whose frequency triples from each term to the next, "
        r"so that for $\param{alpha} \le 1$ the function is rough at every scale down to its highest frequency."
    )
    notes = (
        (
            r"The base is 3. It must be odd, so that $\fn{W}(1 - \x) = -\fn{W}(\x)$ and $[0, 1]$ holds an odd "
            r"number of roots, 1 of them at $\frac{1}{2}$. Other odd bases, such as 5, 7 and 13, make the test "
            "problem about as hard for a solver; 3, the smallest, fits the most terms before the highest frequency "
            "exceeds what 40 halvings of the interval resolve. Weierstrass's own proof required an odd base of at "
            r"least 7; Hardy showed that the series is nowhere differentiable for $\param{alpha} \le 1$ in any "
            "base."
        ),
        (
            r"At $\param{alpha} = 1$, every term adds the same slope at the root at $\frac{1}{2}$, with "
            r"alternating signs, so for an even $\param{n}$ the slope there is 0 and the root is triple."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
