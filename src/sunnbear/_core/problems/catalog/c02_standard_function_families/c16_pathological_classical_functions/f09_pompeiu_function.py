"""This formula is a partial sum of the Pompeiu function, which increases strictly, with 1024 vertical tangents."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import real_root


class PompeiuFunctionParamConditions(ParamConditionsEnum):
    """`PompeiuFunctionParamConditions` holds the conditions on the parameters of `PompeiuFunction`."""

    P_IS_ABOVE_1 = r"$\param{p} > 1$"
    LEVEL_LIES_BETWEEN_VALUES_AT_BOUNDS = (
        r"$\fn{P}(0) < \param{d} < \fn{P}(1)$, about $-1.27$ and $1.31$ at $\param{p} = 2$, so that the "
        "function changes sign on the interval"
    )


class PompeiuFunction(Formula):
    """`PompeiuFunction` is ``P(x - c) - d`` on ``[0, 1]``, with ``P(u) = sum(k = 1 … 1024) k^(-p)*cbrt(u - q_k)``.

    ``q_k`` is the ``k``-th rational in ``(0, 1)`` in lowest terms, in order of denominator, then numerator: 1/2, 1/3,
    2/3, 1/4, 3/4, 1/5, … The 1024 terms hold every rational with a denominator up to 57, and 25 of the 28 with the
    denominator 58.

    Each term is strictly increasing, with a vertical tangent at its ``q_k``, so ``P`` is strictly increasing, with a
    vertical tangent at each ``q_k``, and f has exactly 1 root. For ``p > 1`` the infinite sum converges, and its
    vertical tangents lie at a dense set of x-values; its inverse is Pompeiu's example of a function that is
    differentiable everywhere and whose derivative is 0 on a dense set.

    The interval holds every ``q_k``, and ``P(0) < 0 < P(1)``.

    The sum has 1024 terms, a constant, not a parameter: from 2 terms on, the number of terms barely changes the
    empirical difficulty index, and from 16 terms on, it changes the diversity features less than 1 step of ``p`` or
    ``d`` in the recipes changes them.

    - ``p`` is the power of the weights ``k^(-p)``, above 1, so that the infinite sum converges. A larger ``p`` makes
      the first term, with its vertical tangent at 1/2, dominate.
    - ``d`` is the level, the value of ``P`` at the root, and may be negative. It lies between ``P(0)`` and ``P(1)``,
      about -1.27 and 1.31 at ``p = 2``, so that f changes sign on the interval.

    ``c`` shifts x by ``c`` itself.

    f needs no tiny linear term: on ``[0, 1]``, the slope of the ``k``-th term is at least ``k^(-p)/3``, so the slope of
    ``P`` is above 1/3, and the rounding error of the sum makes f exactly 0 only within about 1e-15 of the root, far
    closer than what bisection's 40 halvings of the interval resolve.
    """

    number = (2, 16, 9)
    name = "Pompeiu function"
    stable_id = "eh9z784h"
    param_names = ("p", "d")
    param_conditions = (PompeiuFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, d: float) -> float:
        """Evaluate ``P(x - c) - d``, enumerating the rationals ``q_k`` as it sums their terms."""
        u = x - c
        # the number of terms is a constant; the class docstring says why
        n_terms = 1024
        total = 0.0
        k = 0
        denominator = 2
        while k < n_terms:
            for numerator in range(1, denominator):
                if math.gcd(numerator, denominator) == 1:
                    k += 1
                    t = u - numerator / denominator
                    total += k ** (-p) * real_root(t, 3)
                    if k >= n_terms:
                        break
            denominator += 1
        return total - d

    def interval_bounds(self, p: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, 1]``."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: one that sweeps ``p`` at ``d = 0``, and one that sweeps ``d`` at ``p = 2``.

        - The sweep of ``p``: from 1.1, just above 1, at which the infinite sum stops converging, to 4, where the
          weights of the other 1023 terms add up to less than 1/10 of the first term's, so that the vertical tangent at
          1/2 dominates.
        - The sweep of ``d``: from -1.2 to 1.2, just inside ``P(0)`` and ``P(1)``, about -1.27 and 1.31, so that the
          root moves among the vertical tangents across most of the interval.
        - Both sweeps take steps of 0.05. The sweep of ``d`` holds levels at which the root lies next to a large
          vertical tangent, where the test problem is harder, such as ``d = 0.1``.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("p", 1.1, 4.0, 0.05), ParamAxis("d", 0.0, 0.0, 1.0)),
                summary=(
                    "The root lies next to the strongest vertical tangent. The more that tangent dominates, the harder "
                    "the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("p", 2.0, 2.0, 1.0), ParamAxis("d", -1.2, 1.2, 0.05)),
                summary=(
                    "The root moves across most of the interval, among the vertical tangents. Test problems are harder "
                    "where it lies next to a strong one."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = PompeiuFunctionParamConditions
        if not p > 1.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_ABOVE_1)

        # at d = 0, f is P(x - c) itself
        pompeiu = self.bind_xc_fun((p, 0.0))
        if not pompeiu(0.0, 0.0) < d < pompeiu(1.0, 0.0):
            return ParamTupleValidity.new_invalid(conditions.LEVEL_LIES_BETWEEN_VALUES_AT_BOUNDS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at p = 60, every term but the first weighs at most 2^-60, so P(u) is cbrt(u - 1/2) to within 1e-18
        FormulaTestCase.value(params={"p": 60.0, "d": 0.0}, x=0.625, c=0.0, expected=0.5),
        FormulaTestCase.value(params={"p": 60.0, "d": 0.0}, x=0.375, c=0.0, expected=-0.5),  # the real cube root
        FormulaTestCase.value(params={"p": 60.0, "d": 0.5}, x=0.625, c=0.0, expected=0.0),  # the root
        # at p = 30 and u = 1/2, the first term is 0, and 1/3 comes before 2/3; the terms from k = 4 on add < 1e-18
        FormulaTestCase.value(
            params={"p": 30.0, "d": 0.0},
            x=0.5,
            c=0.0,
            expected=(2.0**-30 - 3.0**-30) * (1.0 / 6.0) ** (1.0 / 3.0),
            rtol=0.0,
            atol=1e-17,
        ),
        FormulaTestCase.value(params={"p": 60.0, "d": 0.0}, x=0.75, c=0.125, expected=0.5),  # c moves it
        FormulaTestCase.invalid(params={"p": 1.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "d": 1.4}),  # P(1) is about 1.31 at p = 2
        FormulaTestCase.invalid(params={"p": 2.0, "d": -1.3}),  # P(0) is about -1.27 at p = 2
        FormulaTestCase.interval_bounds(params={"p": 2.0, "d": 0.0}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class PompeiuFunctionPresentation(FormulaPresentation, formula=PompeiuFunction):
    """This class declares what a reader sees of `PompeiuFunction`."""

    param_presentations = (
        ParamPresentation(
            "p",
            latex_symbol="p",
            meaning=r"The power of the weights $k^{-\param{p}}$ of the terms, which sets how fast they decay.",
        ),
        ParamPresentation(
            "d", latex_symbol="d", meaning="The level, the value of the sum at the root; it may be negative."
        ),
    )
    definitions = ((r"\fn{P}(\x)", r"\sum_{k=1}^{1024} k^{-\param{p}} \sqrt[3]{\x - q_k}"),)
    expression = r"\fn{P}(\x - \c) - \param{d}"
    interval = "[0, 1]"
    summary = (
        "A partial sum of the Pompeiu function: cube roots centered on 1024 rationals, which make the function "
        "strictly increasing, with 1 root and a vertical tangent at each of those rationals."
    )
    notes = (
        (
            r"Here $q_k$ is the $k$-th rational number in $(0, 1)$ in lowest terms, in order of denominator, then "
            r"numerator: $\frac{1}{2}, \frac{1}{3}, \frac{2}{3}, \frac{1}{4}, \frac{3}{4}, \frac{1}{5}, \ldots$"
        ),
        (
            "The sum is cut off after 1024 terms, which hold the rationals with denominators up to 57 and 25 of "
            "the 28 with the denominator 58; from 2 terms on, the number of terms changes little for a solver, so "
            "it is not a parameter."
        ),
        (
            r"At the largest $\param{p}$ of the recipes, 4, the weights of the terms after the first add up to "
            r"less than $\frac{1}{10}$ of the first term's, so $\fn{P}(\x)$ is close to the single cube root "
            r"$\sqrt[3]{\x - \frac{1}{2}}$, whose vertical tangent at $\frac{1}{2}$ dominates."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
