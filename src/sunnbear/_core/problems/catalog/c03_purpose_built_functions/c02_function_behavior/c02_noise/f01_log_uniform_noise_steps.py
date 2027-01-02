"""This formula is a step function that changes sign at ``x = c``, with steps of pseudo-random, log-uniform size."""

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
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE, centered_uniform_noise

# A step is the set of x-values with the same ``floor(n*x)``, so ``n*x`` grows by 1 across a step. Up to this ``n``,
# float64 rounds ``n*x`` by less than 1/10, which is small compared with that 1.
_HIGHEST_N_STEPS_PER_UNIT = 1e15


class LogUniformNoiseStepsParamConditions(ParamConditionsEnum):
    """`LogUniformNoiseStepsParamConditions` holds the conditions on the parameters of `LogUniformNoiseSteps`."""

    N_IS_IN_RANGE = r"$1 \le \param{n} \le 10^{15}$"
    DECADES_IS_POSITIVE = r"$\param{decades} > 0$"
    FUNCTION_VALUES_ARE_WITHIN_LIMIT = (
        r"$|f| \le 10^{\param{decades}/2} \le 10^{150}$, so that $f$ stays far from overflow for every $\c$ of the "
        "benchmark"
    )


class LogUniformNoiseSteps(Formula):
    """`LogUniformNoiseSteps` is ``sign(x - c)*10^((decades/2)*h(k))`` with ``k = floor(n*x)``, on ``[-1, 1]``.

    ``h`` is `centered_uniform_noise`, which gives every integer ``k`` its own fixed value in [-1, 1). So ``abs(f)``
    is constant on each step, which is the set of x-values with the same ``k`` and is ``1/n`` wide. Over the steps,
    the base-10 logarithm of ``abs(f)`` is spread evenly from ``-decades/2`` to ``decades/2``.

    A solver learns from the sign of f on which side of the sign change x lies, but ``abs(f)`` does not depend on how
    far x is from the sign change. How many different values of ``abs(f)`` a solver's evaluations return depends on
    ``n``:

    - at a small ``n``, the interval that the solver has narrowed down soon lies within 1 or 2 steps, so there are only
      a few different values;
    - from about ``n = 10^12`` on, a step is narrower than the smallest tolerance in x at which the solvers stop, so
      nearly every evaluation returns a different value.

    ``c`` moves the sign change, and leaves ``abs(f)`` unchanged everywhere. f is never 0, and is positive at ``x = c``,
    so it has a change of sign but no root. A bracketing solver narrows its interval down to that change of sign in the
    same way as to a root.
    """

    number = (3, 2, 2, 1)
    name = "Log-uniform noise steps"
    stable_id = "fio0x2oh"
    param_names = ("n", "decades")
    param_conditions = (LogUniformNoiseStepsParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, decades: float) -> float:
        """Evaluate ``abs(f)`` on the step that holds x, with the sign of ``x - c``, which counts as positive at 0."""
        k = float(math.floor(n * x))
        return math.copysign(10.0 ** (decades / 2.0 * centered_uniform_noise(k)), x - c)

    def interval_bounds(self, n: float, decades: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 that sweeps both parameters widely, and 1 at very many steps and many decades.

        - The recipe at very many steps and many decades adds more of the hardest test problems: more steps and more
          decades both make f harder, until the difficulty levels off.
        - ``decades`` starts at 1, because at fewer decades f is close to a jump between 2 constants.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 14.0, 0.25, ParamNotation.POW10),
                    ParamAxis("decades", 0.0, 2.4, 0.2, ParamNotation.POW10),
                ),
                n_tuples=160,
                summary=(
                    "Few to extremely many steps, whose sizes range from moderately to vastly different. More steps "
                    "are harder, and so are larger differences, until the difficulty levels off."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 11.0, 14.0, 0.1, ParamNotation.POW10),
                    ParamAxis("decades", 1.0, 2.4, 0.1, ParamNotation.POW10),
                ),
                n_tuples=100,
                summary=(
                    "Extremely many steps, whose sizes differ by many orders of magnitude. They add more of the "
                    "hardest test problems of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, decades: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogUniformNoiseStepsParamConditions
        if not 1.0 <= n <= _HIGHEST_N_STEPS_PER_UNIT:
            return ParamTupleValidity.new_invalid(conditions.N_IS_IN_RANGE)
        elif not decades > 0.0:
            return ParamTupleValidity.new_invalid(conditions.DECADES_IS_POSITIVE)

        # ``abs(f)`` is largest inside the interval, where the search for the c-range does not check it. The exponent
        # is capped so that the power does not overflow; at the cap, the power already exceeds the limit.
        if not 10.0 ** (0.5 * min(decades, 600.0)) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_WITHIN_LIMIT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(
            params={"n": 4.0, "decades": 6.0}, x=0.3, c=0.0, expected=10.0 ** (3.0 * centered_uniform_noise(1.0))
        ),
        # The next 2 cases lie on the same step, right and left of the sign change.
        FormulaTestCase.value(
            params={"n": 4.0, "decades": 6.0}, x=0.45, c=0.4, expected=10.0 ** (3.0 * centered_uniform_noise(1.0))
        ),
        FormulaTestCase.value(
            params={"n": 4.0, "decades": 6.0}, x=0.3, c=0.4, expected=-(10.0 ** (3.0 * centered_uniform_noise(1.0)))
        ),
        FormulaTestCase.value(
            params={"n": 4.0, "decades": 6.0}, x=-0.3, c=0.0, expected=-(10.0 ** (3.0 * centered_uniform_noise(-2.0)))
        ),
        FormulaTestCase.invalid(params={"n": 0.5, "decades": 1.0}),
        FormulaTestCase.invalid(params={"n": 1e16, "decades": 1.0}),
        FormulaTestCase.invalid(params={"n": 10.0, "decades": 0.0}),
        FormulaTestCase.invalid(params={"n": 10.0, "decades": 400.0}),
        FormulaTestCase.interval_bounds(params={"n": 4.0, "decades": 6.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogUniformNoiseStepsPresentation(FormulaPresentation, formula=LogUniformNoiseSteps):
    """This class declares what a reader sees of `LogUniformNoiseSteps`."""

    param_presentations = (
        ParamPresentation(
            "n", latex_symbol="n", meaning=r"The number of steps per unit of x, each $\frac{1}{\param{n}}$ wide."
        ),
        ParamPresentation("decades", latex_symbol="D", meaning=r"The number of decades that the sizes $|f|$ span."),
    )
    definitions = ((r"\tmp{k}", r"\left\lfloor \param{n} \x \right\rfloor"),)
    expression = r"\operatorname{sgn}(\x - \c) \cdot 10^{\frac{\param{decades}}{2} \centereduniformnoise{\tmp{k}}}"
    interval = "[-1, 1]"
    summary = (
        "Steps of pseudo-random size that change sign once, without a root: the size of each step is log-uniform, and "
        "does not depend on how far the step is from the change of sign."
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the change of sign along the x-axis, and leaves the steps in place.")
