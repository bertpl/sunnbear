"""This formula is the line ``x - c`` times ``exp(s*x)``, with x in the exponent rounded to a multiple of ``1/n``."""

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
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES


class LineTimesSteppedExponentialParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `LineTimesSteppedExponential`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    S_IS_POSITIVE_AND_FUNCTION_VALUE_RATIOS_ARE_IN_FLOAT_RANGE = (
        r"$0 < \param{s} \le 300$, so that the ratio of 2 function values neither underflows nor overflows"
    )


class LineTimesSteppedExponential(Formula):
    """`LineTimesSteppedExponential` is ``(x - c)*exp(s*floor(n*x + 1/2)/n)`` on ``[-1, 1]``.

    It is `LineTimesExponential` with x in the exponent rounded to the nearest multiple of ``1/n``. A step is a range
    of x that rounds to the same multiple: f is a straight line on each step, and jumps from one step to the next.

    - ``n`` is the number of steps per unit of x, a whole number. The jumps lie at ``x = (k + 1/2)/n`` for whole numbers
      ``k``, so the interval holds ``2*n`` of them, none at a bound or at the midpoint.
    - ``s`` is the steepness of the exponential: at each jump, f changes by the factor ``exp(s/n)``.

    The exponential is always positive, so f changes sign only at its root ``x = c``.

    ``c`` shifts the line along x, and leaves the steps in place.
    """

    number = (3, 2, 7, 1)
    name = "Line times stepped exponential"
    stable_id = "gqslj172"
    param_names = ("n", "s")
    param_conditions = (LineTimesSteppedExponentialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, s: float) -> float:
        """Evaluate the line times the exponential of the rounded x."""
        return (x - c) * math.exp(s * math.floor(n * x + 0.5) / n)

    def interval_bounds(self, n: float, s: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipes of ``s``: nearly a line, weak growth and strong growth, each over ``n`` from 1 to 2^10.

        - In the recipe with the smallest ``s``, f is nearly the line ``x - c``, and no jump lies at a bound or at the
          midpoint, so the solvers that fit a curve through the 2 bounds and the midpoint find the root with their first
          fit.
        - ``s`` stops at 10^2, because at a larger ``s`` the test problems get no harder.
        """
        n_axis = ParamAxis("n", 0.0, 10.0, 1.0, ParamNotation.POW2)
        return (
            ParamSubsetGrid(
                axes=(n_axis, ParamAxis("s", -10.0, -8.0, 0.05, ParamNotation.POW10)),
                n_tuples=100,
                summary=(
                    "Almost exactly a straight line, with tiny jumps, which gives the easiest test problems of this "
                    "formula."
                ),
            ),
            ParamSubsetGrid(
                axes=(n_axis, ParamAxis("s", -8.0, 0.0, 0.1, ParamNotation.POW10)),
                n_tuples=100,
                summary=(
                    "From almost a straight line to moderate growth, spread over few to very many jumps. Stronger "
                    "growth is harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(n_axis, ParamAxis("s", 0.0, 2.0, 0.01, ParamNotation.POW10)),
                n_tuples=300,
                summary=(
                    "Moderate to extremely strong growth, spread over few to very many jumps. Both stronger growth and "
                    "more jumps are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, s: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LineTimesSteppedExponentialParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)

        # The limit of ``s`` comes from `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`, applied to f's factor ``exp(g)``: its
        # exponent ``g = s*floor(n*x + 1/2)/n`` lies between ``-s`` and ``s`` on the interval.
        if not 0.0 < s <= HIGHEST_N_DECADES_OF_FUNCTION_VALUES:
            return ParamTupleValidity.new_invalid(conditions.S_IS_POSITIVE_AND_FUNCTION_VALUE_RATIOS_ARE_IN_FLOAT_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "s": 2.0}, x=0.25, c=0.0, expected=0.25),  # x lies on the step around 0
        FormulaTestCase.value(params={"n": 1.0, "s": 2.0}, x=0.75, c=0.0, expected=0.75 * math.exp(2.0), rtol=1e-14),
        FormulaTestCase.value(params={"n": 1.0, "s": 2.0}, x=-0.75, c=0.0, expected=-0.75 * math.exp(-2.0), rtol=1e-14),
        # c shifts the line, and leaves the steps in place
        FormulaTestCase.value(params={"n": 1.0, "s": 2.0}, x=0.75, c=0.25, expected=0.5 * math.exp(2.0), rtol=1e-14),
        # 4 steps per unit of x put x = 0.3 on the step of 1/4
        FormulaTestCase.value(params={"n": 4.0, "s": 2.0}, x=0.3, c=0.0, expected=0.3 * math.exp(0.5), rtol=1e-14),
        FormulaTestCase.value(params={"n": 4.0, "s": 2.0}, x=0.25, c=0.25, expected=0.0),  # x is the root
        FormulaTestCase.invalid(params={"n": 0.0, "s": 1.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "s": 1.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "s": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "s": 400.0}),
        FormulaTestCase.interval_bounds(params={"n": 4.0, "s": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LineTimesSteppedExponentialPresentation(FormulaPresentation, formula=LineTimesSteppedExponential):
    """This class declares what a reader sees of `LineTimesSteppedExponential`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning=r"The number of steps per unit of $\x$."),
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=(
                r"The steepness of the exponential: at each jump, $f$ changes by the factor "
                r"$\exp\left(\frac{\param{s}}{\param{n}}\right)$."
            ),
        ),
    )
    expression = (
        r"(\x - \c) \exp\left(\frac{\param{s}}{\param{n}} \left\lfloor \param{n} \x + \frac{1}{2} \right\rfloor\right)"
    )
    interval = "[-1, 1]"
    summary = (
        "A straight line times an exponential that grows in steps: a straight line on each step, and a jump from one "
        "step to the next."
    )
    notes = (
        r'It is the formula "Line times exponential" with $\x$ in the exponent rounded to the nearest multiple of '
        r"$\frac{1}{\param{n}}$.",
        r"The jumps lie at $\x = \frac{k + 1/2}{\param{n}}$ for whole numbers $k$: $2 \param{n}$ of them in the "
        "interval, none at a bound or at the midpoint.",
        r"The exponential is always positive, so $f$ changes sign only at its root $\x = \c$.",
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the line along the x-axis, and leaves the steps in place.")
