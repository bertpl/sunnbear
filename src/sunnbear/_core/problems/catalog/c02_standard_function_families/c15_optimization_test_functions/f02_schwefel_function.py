"""This formula is the Schwefel function in 1 dimension minus a level: waves that get higher and wider with x."""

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
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX


class SchwefelFunctionParamConditions(ParamConditionsEnum):
    """`SchwefelFunctionParamConditions` holds the conditions on the parameters of `SchwefelFunction`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    D_IS_POSITIVE_AND_BELOW_VALUE_AT_UPPER_BOUND = (
        r"$0 < \param{d} < \left(\left(2 \param{n} - \frac{1}{2}\right) \pi\right)^2$, so that the level lies below "
        "the function's value at the upper bound"
    )


class SchwefelFunction(Formula):
    """`SchwefelFunction` is ``F(x*exp(-c/n)) - d`` on ``[0, ((2*n - 1/2)*pi)^2]``, with the Schwefel function ``F``.

    ``F(u) = -u*sin(sqrt(abs(u)))`` has waves that get higher and wider with the distance from 0. Its k-th crest right
    of 0 lies just right of ``u = ((2*k - 1/2)*pi)^2``, where the sine is -1 and ``F(u) = u``: 22.2, 120.9, 298.6 and
    so on.

    - ``n`` is the number of crests, an integer of at least 1. The upper bound lies next to the top of the n-th crest.
      The interval follows from ``n``, because at a round upper bound the function would often be negative, and f would
      then have the same sign at both bounds.
    - ``d`` is the level, above 0 and below the function's value at the upper bound. A level below the first crest has
      ``2*n - 1`` roots, and a level above 1 or more crests has fewer.

    ``c`` scales x. The waves get wider with x, so a shift that is small enough for the first wave would be tiny beside
    the later ones, and would hardly change a solver's trajectory.

    With the exponent ``-c/n``, ``c`` changes the phase ``sqrt(u)`` at the upper bound by about ``pi*c`` at every ``n``.

    The function as usually published adds the constant 418.9829, which the level ``d`` replaces here.

    References:
        - Schwefel, H.-P. (1981). Numerical Optimization of Computer Models. Wiley.
    """

    number = (2, 15, 2)
    name = "Schwefel function"
    stable_id = "l3sqhiz3"
    param_names = ("n", "d")
    param_conditions = (SchwefelFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float) -> float:
        """Evaluate ``F(x*exp(-c/n)) - d``."""
        u = x * math.exp(-c / n)
        return -u * math.sin(math.sqrt(abs(u))) - d

    def interval_bounds(self, n: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, ((2*n - 1/2)*pi)^2]``."""
        return (0.0, ((2.0 * n - 0.5) * math.pi) ** 2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: levels below every crest, and levels above the first crests.

        - A low level: ``d`` from 2^-20 to 2^4, below the first crest, and ``n`` from 1 to 2^16. The test problems
          get harder up to about 2^10 crests, and stay about as hard up to 2^16. With more crests, they get easier, and
          a few solves end without a correct root.
        - A high level: ``d`` from 2^6, above the first crest, to 2^44, and ``n`` from 2^3 to 2^20. More crests alone
          don't make a test problem steadily harder, but a higher level does, so the levels grow with the interval.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 16.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -20.0, 4.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=200,
                summary=(
                    "The level lies below every crest, so all waves of the interval cross it, from a single wave to an "
                    "extremely large number of waves."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 3.0, 20.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", 6.0, 44.0, 2.0, ParamNotation.POW2),
                ),
                summary=(
                    "The level lies above the first crest only, or above more crests, up to more than half of them. "
                    "Wider intervals and higher levels make the test problems harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SchwefelFunctionParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)

        _, upper_bound = self.interval_bounds(n, d)
        if not 0.0 < d < upper_bound:
            return ParamTupleValidity.new_invalid(conditions.D_IS_POSITIVE_AND_BELOW_VALUE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0, "d": 1.0}, x=0.0, c=0.0, expected=-1.0),  # the lower bound
        # sqrt(x) = 1.5*pi, where the sine is -1
        FormulaTestCase.value(
            params={"n": 2.0, "d": 1.0}, x=2.25 * math.pi**2, c=0.0, expected=2.25 * math.pi**2 - 1.0
        ),
        # sqrt(x) = pi/2, where the sine is 1
        FormulaTestCase.value(
            params={"n": 2.0, "d": 1.0}, x=0.25 * math.pi**2, c=0.0, expected=-0.25 * math.pi**2 - 1.0
        ),
        # c moves the x-value with the phase 1.5*pi to 2.25*pi^2*exp(c/n)
        FormulaTestCase.value(
            params={"n": 2.0, "d": 1.0},
            x=2.25 * math.pi**2 * math.exp(0.25),
            c=0.5,
            expected=2.25 * math.pi**2 - 1.0,
        ),
        FormulaTestCase.invalid(params={"n": 0.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "d": 1.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 32.0}),  # above the first crest
        FormulaTestCase.interval_bounds(params={"n": 1.0, "d": 1.0}, expected=(0.0, 2.25 * math.pi**2)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SchwefelFunctionPresentation(FormulaPresentation, formula=SchwefelFunction):
    """This class declares what a reader sees of `SchwefelFunction`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning="The number of crests in the interval, which ends next to the top of the last one.",
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The level."),
    )
    definitions = ((r"\tmp{u}", r"\x e^{-\c / \param{n}}"),)
    expression = r"-\tmp{u} \sin\left(\sqrt{|\tmp{u}|}\right) - \param{d}"
    interval = r"\left[0, \left(\left(2 \param{n} - \frac{1}{2}\right) \pi\right)^2\right]"
    summary = (
        "The Schwefel function minus a level: waves that get higher and wider along the interval, so that a level has "
        "from 1 to very many roots."
    )
    notes = (
        r"The formula scales $\x$ by a factor that depends on $\c$. The waves get wider with $\x$, so a shift that is "
        r"small enough for the first wave would be tiny beside the later ones.",
        r"The division of $\c$ by $\param{n}$ gives $\c$ about the same effect on the last waves of every interval.",
        r"At the upper bound, for $\c = 0$, the sine is -1, and the top of the last crest lies just right of it.",
        "The interval follows from a number of crests, because at a round upper bound the function would often be "
        r"negative, and $f$ would then have the same sign at both bounds.",
        "The function was published to test minimizers. As it is usually written, it adds the constant 418.9829, which "
        "makes its lowest value on $[-500, 500]$ about 0. The formula leaves that constant out, because the level has "
        "the same effect.",
        "Left of 0, the function has the same values with the opposite sign, so the interval starts at 0.",
    )
    effect_of_c = ScalesX()
