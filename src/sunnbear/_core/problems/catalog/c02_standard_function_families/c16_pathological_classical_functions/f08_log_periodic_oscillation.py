"""This formula is a log-periodic oscillation, whose roots accumulate geometrically at 0."""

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
from sunnbear._core.utils.math_functions import signed_power


class LogPeriodicOscillationParamConditions(ParamConditionsEnum):
    """`LogPeriodicOscillationParamConditions` holds the conditions on the parameters of `LogPeriodicOscillation`."""

    ALPHA_IS_NOT_NEGATIVE = r"$\param{alpha} \ge 0$"
    BETA_IS_POSITIVE = r"$\param{beta} > 0$"


class LogPeriodicOscillation(Formula):
    """`LogPeriodicOscillation` is ``g(x - c)`` on ``[-1, 1]``, with the log-periodic oscillation ``g``.

    ``g(u) = sign(u)*abs(u)^alpha*cos(beta*log(abs(u)))``, and ``g(0) = 0``. For ``u > 0``, ``g(u)`` is the real part
    of the complex power ``u^(alpha + i*beta)``, so ``g`` is log-periodic:
    ``g(u*exp(-2*pi/beta)) = exp(-2*pi*alpha/beta)*g(u)``. Its roots ``exp(-(k + 1/2)*pi/beta)``, for every integer
    ``k`` of at least 0, and their negatives accumulate geometrically at 0: each root is a factor ``exp(-pi/beta)``
    closer to 0 than the one before, whereas the roots of `Chirp` accumulate as ``k^(-1/beta)``.

    At the bounds, ``log(abs(u))`` is 0, so ``g(-1) = -1`` and ``g(1) = 1`` for every ``alpha`` and ``beta``, and the
    interval holds every root at ``c = 0``.

    - ``alpha`` is at least 0: the power of the amplitude ``abs(u)^alpha``, and the Hölder exponent of ``g`` at 0, as
      in `Chirp`.
    - ``beta`` is positive: the rate of the oscillation in ``log(abs(u))``, whose period there is ``2*pi/beta``.

    ``c`` shifts x by ``c`` itself.

    The formula needs no tiny linear term: ``cos(beta*log(abs(u)))`` is finite for every float64 ``u`` other than 0, so
    f is exactly 0 only where ``abs(u)^alpha`` underflows, within about ``2^(-1075/alpha)`` of 0. For the recipes'
    ``alpha`` of at most 4, that is within about 1e-81 of 0, far closer than what bisection's 40 halvings of the
    interval resolve.
    """

    number = (2, 16, 8)
    name = "Log-periodic oscillation"
    stable_id = "d4bhc604"
    param_names = ("alpha", "beta")
    param_conditions = (LogPeriodicOscillationParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, beta: float) -> float:
        """Evaluate ``g(x - c)``."""
        u = x - c
        abs_u = abs(u)
        if abs_u == 0.0:
            return 0.0
        else:
            return signed_power(u, alpha) * math.cos(beta * math.log(abs_u))

    def interval_bounds(self, alpha: float, beta: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: one that sweeps ``beta`` at ``alpha = 1``, and one that sweeps ``alpha`` at ``beta = 8``.

        - The sweep of ``beta``: from 1/4 to 2^11. At 1/4, only the 2 largest roots on each side of 0 lie farther from
          0 than what bisection's 40 halvings of the interval resolve.
        - The sweep of ``alpha``: from 0 to 4 at ``beta = 8``, as the sweep of ``alpha`` of `Chirp`.
        - Both sweeps take steps of 0.1, in the exponent of ``beta`` and in ``alpha``, as those of `Chirp` do. The 2
          sweeps meet at ``alpha = 1, beta = 8``.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("alpha", 1.0, 1.0, 1.0), ParamAxis("beta", -2.0, 11.0, 0.1, ParamNotation.POW2)),
                summary=(
                    "From a slow oscillation, with only a few roots that a solver can tell apart, to a very fast one. "
                    "Slow oscillations are the easiest, except for the very slowest."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("alpha", 0.0, 4.0, 0.1), ParamAxis("beta", 8.0, 8.0, 1.0)),
                summary=(
                    "An oscillation of moderate speed, with an amplitude from constant to quickly fading toward the "
                    "root. The difficulty hardly changes."
                ),
            ),
        )

    def check_param_tuple_validity(self, alpha: float, beta: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogPeriodicOscillationParamConditions
        if not alpha >= 0.0:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_NOT_NEGATIVE)
        elif not beta > 0.0:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"alpha": 1.0, "beta": 4.0}, x=1.0, c=0.0, expected=1.0),  # the upper bound
        FormulaTestCase.value(params={"alpha": 1.0, "beta": 4.0}, x=-1.0, c=0.0, expected=-1.0),  # the lower bound
        FormulaTestCase.value(params={"alpha": 1.0, "beta": 4.0}, x=0.0, c=0.0, expected=0.0),  # the root at 0
        # the largest root, exp(-pi/(2*beta))
        FormulaTestCase.value(params={"alpha": 1.0, "beta": 4.0}, x=math.exp(-math.pi / 8.0), c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 1.0}, x=0.5, c=0.0, expected=0.25 * math.cos(math.log(0.5))
        ),
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 1.0}, x=-0.5, c=0.0, expected=-0.25 * math.cos(math.log(0.5))
        ),
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 1.0}, x=0.75, c=0.25, expected=0.25 * math.cos(math.log(0.5))
        ),  # c moves it
        FormulaTestCase.invalid(params={"alpha": -0.5, "beta": 1.0}),
        FormulaTestCase.invalid(params={"alpha": 1.0, "beta": 0.0}),
        FormulaTestCase.interval_bounds(params={"alpha": 1.0, "beta": 8.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogPeriodicOscillationPresentation(FormulaPresentation, formula=LogPeriodicOscillation):
    """This class declares what a reader sees of `LogPeriodicOscillation`."""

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
                r"The rate of the oscillation in $\ln(|\x - \c|)$, whose period there is "
                r"$\frac{2 \pi}{\param{beta}}$."
            ),
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } \tmp{u} = 0 \\ "
        r"\signedpower{\tmp{u}}{\param{alpha}} \cos(\param{beta} \ln(|\tmp{u}|)) "
        r"& \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = (
        r"A log-periodic oscillation, the real part of a complex power of $\x - \c$, whose roots accumulate at the "
        r"root at $\x = \c$ from both sides, each a constant factor closer to it than the one before, with an "
        "amplitude that is a power of the distance to it."
    )
    notes = (
        (
            "Unlike the chirp, the formula needs no tiny linear term to keep $f$ from being exactly 0 "
            r"next to $\tmp{u} = 0$: $\cos(\param{beta} \ln(|\tmp{u}|))$ is finite for every float other than 0, "
            r"so $f$ is exactly 0 only where $|\tmp{u}|^{\param{alpha}}$ underflows, far closer to $\tmp{u} = 0$ "
            "than bisection resolves."
        ),
        (
            r"At the smallest $\param{beta}$ of the recipes, $\frac{1}{4}$, only the 2 largest roots on each side "
            r"of $\tmp{u} = 0$ lie farther from it than bisection resolves."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
