"""This formula is a signed power of the sum of a sawtooth and a rising line, with a flat root on many of the teeth."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    TINY_LINEAR_TERM_SLOPE,
    signed_power,
    tiny_linear_term,
)

# ``abs(h)`` stays below 2.5 while ``abs(c)`` is below 1, so ``abs(f)`` stays at or below `HIGHEST_ABS_FUNCTION_VALUE`
# at a power up to `_HIGHEST_POWER`. The formula limits ``abs(f)`` itself, because ``abs(h)`` is largest on a
# tooth inside the interval, where the search for the c-range does not check ``abs(f)``.
_HIGHEST_POWER = math.log(HIGHEST_ABS_FUNCTION_VALUE) / math.log(2.5)


class SawtoothPowerParamConditions(ParamConditionsEnum):
    """`SawtoothPowerParamConditions` holds the conditions on the parameters of `SawtoothPower`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    P_IS_ABOVE_1 = r"$\param{p} > 1$, so that the roots are flat"
    FUNCTION_VALUES_ARE_SQUARABLE = (
        r"$2.5^{\param{p}} \le 10^{150}$, where 2.5 is an upper bound of $|\tmp{h}|$: some solvers square the "
        r"function's values, so $|f|$ must stay at or below $10^{150}$ for every $\c$ of the benchmark"
    )


class SawtoothPower(Formula):
    """`SawtoothPower` is ``sign(h)*abs(h)^p + TINY_LINEAR_TERM_SLOPE*h`` on ``[-1, 1]``, with ``h`` a sawtooth.

    ``h = x + n*x - floor(n*x + 1/2) - c`` is the sum of a sawtooth, with teeth of width ``1/n`` and height 1, and a
    line that rises by 1 per unit of x:

    - each tooth that reaches 0 crosses it once, at ``x = (k + c)/(n + 1)`` for an integer ``k``. The function has a
      flat root there, because the power ``p`` lies above 1;
    - between 2 of these teeth, ``h`` jumps down by 1, so the function changes sign there too, without a root.

    The teeth that reach 0 fill a band of width about 1 around the middle of the interval, so there are about ``n`` of
    them.

    ``n`` is an integer, so that each bound of the interval lies in the middle of a tooth. At the 2 bounds, ``h`` is
    then ``-1 - c`` and ``1 - c``, so the function has opposite signs there for every ``c`` between -1 and 1.

    ``c`` is subtracted from the sawtooth before the power. ``c`` moves every root by ``1/(n + 1)`` per unit, but leaves
    the jumps where they are.

    The linear term keeps the function from being exactly 0 next to a root, where ``abs(h)^p`` underflows for a large
    ``p``, as `SignedPower1` explains for the same term.
    """

    number = (3, 1, 4, 2)
    name = "Sawtooth power"
    stable_id = "j0p1km5i"
    param_names = ("n", "p")
    param_conditions = (SawtoothPowerParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, p: float) -> float:
        """Evaluate the signed power of the sawtooth ``h``, plus the linear term."""
        h = x + (n * x - math.floor(n * x + 0.5)) - c
        return signed_power(h, p) + tiny_linear_term(h)

    def interval_bounds(self, n: float, p: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 that sweeps both parameters widely, and 1 at large powers with fewer teeth.

        The recipe at large powers holds the hardest test problems: up to a power of about 20, a test problem is harder
        with flatter roots, and easier with more teeth.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 6.0, 0.25, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("p", 1.0, 5.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=100,
                summary=(
                    "Moderately to very flat roots, on few to about a million teeth. Test problems get harder with "
                    "flatter roots, and easier with more teeth."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 3.0, 0.25, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("p", 3.0, 5.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=50,
                summary=(
                    "Very flat roots, on few to moderately many teeth. This gives the hardest test problems of this "
                    "formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, p: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SawtoothPowerParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)
        elif not p > 1.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_ABOVE_1)
        elif not p <= _HIGHEST_POWER:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0, "p": 2.0}, x=0.125, c=0.0, expected=0.140625),  # h = 1/8 + 1/4
        FormulaTestCase.value(params={"n": 2.0, "p": 2.0}, x=-0.125, c=0.0, expected=-0.140625),
        # at a jump, the function takes the lower value
        FormulaTestCase.value(params={"n": 2.0, "p": 2.0}, x=0.25, c=0.0, expected=-0.0625),
        FormulaTestCase.value(params={"n": 2.0, "p": 3.0}, x=0.0, c=0.0, expected=0.0),  # a root
        FormulaTestCase.value(params={"n": 2.0, "p": 2.0}, x=1.0, c=0.0, expected=1.0),  # the upper bound
        FormulaTestCase.value(params={"n": 2.0, "p": 2.0}, x=0.125, c=0.375, expected=0.0),  # c moves the root
        # (2^-30)^40 underflows to 0, so only the linear term is left
        FormulaTestCase.value(
            params={"n": 1.0, "p": 40.0},
            x=2.0**-31,
            c=0.0,
            expected=2.0**-30 * TINY_LINEAR_TERM_SLOPE,
            rtol=1e-12,
            atol=0.0,
        ),
        FormulaTestCase.invalid(params={"n": 0.0, "p": 2.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "p": 2.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "p": 1.0}),  # not flat at the roots
        FormulaTestCase.invalid(params={"n": 1.0, "p": 400.0}),  # f can get too large on a tooth
        FormulaTestCase.interval_bounds(params={"n": 2.0, "p": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SawtoothPowerPresentation(FormulaPresentation, formula=SawtoothPower):
    """This class declares what a reader sees of `SawtoothPower`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of teeth per unit of x."),
        ParamPresentation("p", latex_symbol="p"),
    )
    definitions = (
        (
            r"\tmp{h}",
            r"\x + \param{n} \x - \left\lfloor \param{n} \x + \frac{1}{2} \right\rfloor - \c",
        ),
    )
    expression = r"\signedpower{\tmp{h}}{\param{p}} + \tinylinearterm{\tmp{h}}"
    interval = "[-1, 1]"
    summary = (
        "The sum of a sawtooth and a rising line, raised to a power with its sign kept: a flat root on each of the "
        "teeth near the middle of the interval and, between 2 of these teeth, a jump at which the sign changes without "
        "a root."
    )
    notes = (
        r"This formula generalizes the test problem “Sawtooth Cube” of Oliveira and Takahashi (2021), "
        r"ill-behaved function 12 of their Table 1: at $\param{n} = 100$, $\param{p} = 3$ and $\c = \frac{1}{20}$, the "
        r"published function is $8 f$, apart from $\tinylinearterm{\tmp{h}}$.",
        r"Next to a root, $\signedpower{\tmp{h}}{\param{p}}$ underflows to 0 for a large $\param{p}$, so the function "
        r"is $\tinylinearterm{\tmp{h}}$ alone there.",
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the sawtooth along the y-axis before it is raised to the power.")
