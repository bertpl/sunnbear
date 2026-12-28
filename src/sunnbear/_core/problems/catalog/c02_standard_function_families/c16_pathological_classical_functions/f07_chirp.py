"""This formula is an odd chirp, an oscillation whose roots accumulate at 0, plus a tiny linear term."""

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
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE, signed_power, tiny_linear_term

# `LOG_LARGEST_PHASE` is the logarithm of 1.7e308, the largest phase ``abs(u)^(-beta)`` that the formula evaluates. It
# lies just below the largest float64 value, about 1.8e308, so that the rounding of ``-beta*log(abs(u))`` never lets
# the power overflow.
LOG_LARGEST_PHASE = math.log(1.7e308)


class ChirpParamConditions(ParamConditionsEnum):
    """`ChirpParamConditions` holds the conditions on the parameters of `Chirp`."""

    ALPHA_IS_NOT_NEGATIVE = r"$\param{alpha} \ge 0$"
    BETA_IS_POSITIVE = r"$\param{beta} > 0$"


class Chirp(Formula):
    """`Chirp` is ``g(x - c) + TINY_LINEAR_TERM_SLOPE*(x - c)`` on ``[-1, 1]``, with the odd chirp ``g``.

    ``g(u) = sign(u)*abs(u)^alpha*sin(abs(u)^(-beta))``, and ``g(0) = 0``. ``g`` oscillates ever faster toward 0: its
    roots ``(k*pi)^(-1/beta)``, for every integer ``k`` of at least 1, and their negatives accumulate at 0 from both
    sides. ``alpha`` is the Hölder exponent of ``g`` at 0.

    The chirp of wavelet analysis, ``abs(u)^alpha*sin(abs(u)^(-beta))``, is even, so it has the same sign at both
    bounds; its odd form ``g`` changes sign across the interval.

    ``g`` holds classical examples at these ``(alpha, beta)``:

    - ``sin(1/u)`` at ``(0, 1)``;
    - ``abs(u)*sin(1/u)`` at ``(1, 1)``;
    - ``u^2*sin(1/u)`` at ``(2, 1)``.

    The textbook ``u*sin(1/u)`` is even.

    At the bounds, ``abs(u)^(-beta)`` is 1 for every ``beta``, so ``g(-1) = -sin(1)`` and ``g(1) = sin(1)``, and the
    interval holds every root at ``c = 0``.

    - ``alpha`` is at least 0: the power of the amplitude ``abs(u)^alpha``, which is constant at ``alpha = 0``.
    - ``beta`` is positive: the rate of the oscillation, whose phase ``abs(u)^(-beta)`` grows faster toward 0 for a
      larger ``beta``.

    ``c`` shifts x by ``c`` itself.

    Within about ``10^(-308/beta)`` of 0, ``abs(u)^(-beta)`` exceeds the largest float64 value, so ``g`` cannot be
    evaluated there, and f is the tiny linear term alone. From ``beta`` of about 26 on, that band is wider than what
    bisection's 40 halvings of the interval resolve, and without the term f would be exactly 0 on it. With the term, f
    is exactly 0 only within about 5e-48 of 0, where the term underflows too.

    The term is anchored at the chirp's root 0, as the category's rule for exact zeros of f says.
    """

    number = (2, 16, 7)
    name = "Chirp"
    stable_id = "zejpc6zf"
    param_names = ("alpha", "beta")
    param_conditions = (ChirpParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, beta: float) -> float:
        """Evaluate ``g(u) + TINY_LINEAR_TERM_SLOPE*u`` at ``u = x - c``."""
        u = x - c
        abs_u = abs(u)
        if abs_u == 0.0:
            return 0.0
        # where the phase abs(u)^(-beta) would reach 1.7e308, f is the term alone; the comparison uses the phase's
        # logarithm, because plain Python, unlike numba-compiled code, raises where the power overflows
        elif -beta * math.log(abs_u) >= LOG_LARGEST_PHASE:
            return tiny_linear_term(u)
        else:
            return signed_power(u, alpha) * math.sin(abs_u ** (-beta)) + tiny_linear_term(u)

    def interval_bounds(self, alpha: float, beta: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: sweeps of ``beta`` at ``alpha = 1`` and of ``alpha`` at ``beta = 1``, and a spread subset.

        - The sweep of ``beta``: from 2^-6 to 2^6, at ``alpha = 1``, the power of the amplitude of the classical
          ``abs(u)*sin(1/u)``, which the sweep passes at ``beta = 1``. At 2^-6, every root other than 0 lies within
          ``pi^-64``, about 1.5e-32, of 0, far closer than what bisection's 40 halvings of the interval resolve. From
          about 2^5 on, the core solver configs spend about as many evaluations at every ``beta``, so the sweep ends at
          2^6.
        - The sweep of ``alpha``: from 0, a constant amplitude, to 4, at ``beta = 1``, the rate of the 3 classical
          examples, which the sweep passes at ``alpha`` = 0, 1 and 2.
        - The subset: 650 pairs of ``alpha`` on the grid of its sweep and ``beta`` from 2^-6 to 2^5, because from 2^5 on
          the core solver configs spend about as many evaluations at every ``beta``.
        - The range of ``alpha``: at a small ``beta``, Illinois, Brent and TOMS 748 spend the most evaluations from
          about ``alpha = 1.5`` on; at a large ``beta``, their counts at ``alpha = 4`` are back to about those at
          ``alpha = 0``, so the range ends at 4.
        - Steps of 0.1, in ``alpha`` and in the exponent of ``beta``, resolve the changes of difficulty within a
          doubling of ``beta``. The sweep of ``beta`` takes steps of 0.05 in the exponent, because the benchmark suites
          pick its candidates far more often than a random draw within each difficulty bin would.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("alpha", 1.0, 1.0, 1.0), ParamAxis("beta", -6.0, 6.0, 0.05, ParamNotation.POW2)),
                summary=(
                    "From an oscillation confined to a tiny neighborhood of the root to one that fills almost the "
                    "whole interval. The fastest oscillations are the hardest here."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("alpha", 0.0, 4.0, 0.1), ParamAxis("beta", 1.0, 1.0, 1.0)),
                summary=(
                    r"From the constant amplitude of $\sin(1/\x)$ to an amplitude that fades quickly toward the root. "
                    "The difficulty hardly changes."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("alpha", 0.0, 4.0, 0.1), ParamAxis("beta", -6.0, 5.0, 0.1, ParamNotation.POW2)),
                n_tuples=650,
                summary=(
                    "Slow to fast oscillations, with an amplitude from constant to quickly fading toward the root. The "
                    "hardest test problems combine a slow oscillation with a quickly fading amplitude."
                ),
            ),
        )

    def check_param_tuple_validity(self, alpha: float, beta: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ChirpParamConditions
        if not alpha >= 0.0:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_NOT_NEGATIVE)
        elif not beta > 0.0:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"alpha": 2.0, "beta": 1.0}, x=0.1, c=0.0, expected=0.01 * math.sin(10.0)),
        FormulaTestCase.value(params={"alpha": 2.0, "beta": 1.0}, x=-0.1, c=0.0, expected=-0.01 * math.sin(10.0)),
        FormulaTestCase.value(params={"alpha": 0.5, "beta": 4.0}, x=1.0, c=0.0, expected=math.sin(1.0)),  # the bound
        FormulaTestCase.value(params={"alpha": 1.0, "beta": 8.0}, x=0.0, c=0.0, expected=0.0),  # the root at 0
        # the phase 1e-10^(-64) overflows, so only the linear term is left
        FormulaTestCase.value(
            params={"alpha": 1.0, "beta": 64.0}, x=1e-10, c=0.0, expected=1e-10 * TINY_LINEAR_TERM_SLOPE, atol=0.0
        ),
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 1.0}, x=0.35, c=0.25, expected=0.01 * math.sin(10.0)
        ),  # c moves it
        FormulaTestCase.invalid(params={"alpha": -0.5, "beta": 1.0}),
        FormulaTestCase.invalid(params={"alpha": 1.0, "beta": 0.0}),
        FormulaTestCase.interval_bounds(params={"alpha": 1.0, "beta": 8.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChirpPresentation(FormulaPresentation, formula=Chirp):
    """This class declares what a reader sees of `Chirp`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=(
                r"The power of the amplitude $|\x - \c|^{\param{alpha}}$, and the Hölder exponent at the root at "
                r"$\x = \c$, where the other roots accumulate."
            ),
        ),
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=(
                r"The rate of the oscillation: the larger $\param{beta}$ is, the faster the phase "
                r"$|\x - \c|^{-\param{beta}}$ grows toward the root at $\x = \c$."
            ),
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } \tmp{u} = 0 \\ "
        r"\signedpower{\tmp{u}}{\param{alpha}} \sin\left(|\tmp{u}|^{-\param{beta}}\right) "
        r"+ \tinylinearterm{\tmp{u}} & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = (
        r"An odd chirp: an oscillation whose frequency grows without bound toward the root at $\x = \c$, so that "
        "infinitely many roots accumulate at that root from both sides, with an amplitude that is a power of the "
        "distance to it."
    )
    notes = (
        (
            r"Within about $10^{-308 / \param{beta}}$ of $\tmp{u} = 0$, $|\tmp{u}|^{-\param{beta}}$ overflows, so $f$ "
            r"is $\tinylinearterm{\tmp{u}}$ alone there."
        ),
        (
            r"The formula takes the odd form of the chirp, "
            r"$\signedpower{\tmp{u}}{\param{alpha}} \sin\left(|\tmp{u}|^{-\param{beta}}\right)$, "
            r"so that $f$ changes sign across $[-1, 1]$; the chirp of wavelet analysis is the even form "
            r"$|\tmp{u}|^{\param{alpha}} \sin\left(|\tmp{u}|^{-\param{beta}}\right)$."
        ),
        (
            r"At the smallest $\param{beta}$ of the recipes, $2^{-6}$, every root other than $\tmp{u} = 0$ lies "
            r"within $\pi^{-64}$, about $1.5 \cdot 10^{-32}$, of it, far closer than bisection resolves, so $f$ "
            r"changes sign as if at a single root."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
