"""This formula is the Griewank function in 1 dimension minus a level: regular waves on a very wide parabola."""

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


class GriewankFunctionParamConditions(ParamConditionsEnum):
    """`GriewankFunctionParamConditions` holds the conditions on the parameters of `GriewankFunction`."""

    D_IS_POSITIVE = r"$\param{d} > 0$"
    B_IS_POSITIVE = r"$\param{b} > 0$"
    FUNCTION_IS_POSITIVE_AT_UPPER_BOUND = r"$f(\param{b}, 0) > 0$, so that $f$ changes sign on the interval"


class GriewankFunction(Formula):
    """`GriewankFunction` is ``F(x - c) - d`` on ``[0, b]``, with the Griewank function ``F`` in 1 dimension.

    ``F(u) = u^2/4000 - cos(u) + 1`` has waves of height 2 and period ``2*pi`` on a parabola that rises by 2 only at
    ``abs(u)`` of about 89. ``F`` is 0 at 0 and positive everywhere else.

    - ``d`` is the level, above 0. The number of roots grows with the level, up to 29 at ``d = 2``, the height of the
      waves. Above that level, the number falls, and from about ``d = 60`` on it lies between 1 and 3.
    - ``b`` is the upper bound of the interval. A tuple is valid only when ``F(b)`` lies above ``d``.

    ``c`` shifts x, so the minimum lies at ``x = c``.

    References:
        - Griewank, A. O. (1981). Generalized descent for global optimization. Journal of Optimization Theory and
          Applications 34(1), 11-39. https://doi.org/10.1007/BF00933356
    """

    number = (2, 15, 3)
    name = "Griewank function"
    stable_id = "oa4e9oh8"
    param_names = ("d", "b")
    param_conditions = (GriewankFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, b: float) -> float:
        """Evaluate ``F(x - c) - d``, with ``F`` as a sum of 2 squares: ``1 - cos(u)`` equals ``2*sin(u/2)^2``."""
        u = x - c
        return u * u / 4000.0 + 2.0 * math.sin(0.5 * u) ** 2 - d

    def interval_bounds(self, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: few waves, many waves, and levels further up the parabola.

        - Few waves: ``b`` from 4 to 46, up to about 7 waves. The tops of all of them lie above every level.
        - Many waves: ``d`` from 0.05 to 2, with 5 to 29 roots, all below the smallest upper bound, 2^7.
        - Further up the parabola: ``d`` from 2 to 2^8, and ``b`` from 2^11 on, where the parabola lies far above every
          level.

        No recipe puts the root next to the minimum at 0: the function is nearly a cosine there, and `Cosine` covers a
        root next to an extremum of a cosine.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", 0.1, 1.5, 0.05), ParamAxis("b", 4.0, 46.0, 1.0)),
                n_tuples=120,
                summary=(
                    "The interval holds at most a few waves of nearly equal height, and some or all of them cross the "
                    "level."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", 0.05, 2.0, 0.05), ParamAxis("b", 7.0, 30.0, 1.0, ParamNotation.POW2)),
                n_tuples=140,
                summary=(
                    "Several to many waves cross the level before the parabola itself rises above that level. The "
                    "widest intervals give the hardest test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 1.0, 8.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", 11.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=135,
                summary=(
                    "The level lies from about the height of the first waves to far above them, so the function "
                    "crosses it further up the parabola. The wider the interval, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GriewankFunctionParamConditions
        if not d > 0.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_POSITIVE)
        elif not b > 0.0:
            return ParamTupleValidity.new_invalid(conditions.B_IS_POSITIVE)
        elif not self._has_opposite_signs_at_bounds(d, b):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_POSITIVE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.5, "b": 64.0}, x=0.0, c=0.0, expected=-0.5),  # the minimum
        # at the top of the first wave, cos(u) is -1
        FormulaTestCase.value(params={"d": 0.5, "b": 64.0}, x=math.pi, c=0.0, expected=math.pi**2 / 4000.0 + 1.5),
        FormulaTestCase.value(params={"d": 0.5, "b": 64.0}, x=20.0, c=0.0, expected=0.6 - math.cos(20.0)),
        # c moves the minimum to x = 2, and F is even
        FormulaTestCase.value(params={"d": 0.5, "b": 64.0}, x=0.0, c=2.0, expected=0.501 - math.cos(2.0)),
        FormulaTestCase.invalid(params={"d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"d": 0.5, "b": -4.0}),
        FormulaTestCase.invalid(params={"d": 4.0, "b": 64.0}),  # F(64) is about 1.6
        FormulaTestCase.interval_bounds(params={"d": 0.5, "b": 64.0}, expected=(0.0, 64.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GriewankFunctionPresentation(FormulaPresentation, formula=GriewankFunction):
    """This class declares what a reader sees of `GriewankFunction`."""

    param_presentations = (
        ParamPresentation("d", latex_symbol="d", meaning="The level, which sets the number of roots."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\frac{\tmp{u}^2}{4000} - \cos(\tmp{u}) + 1 - \param{d}"
    interval = r"[0, \param{b}]"
    summary = (
        "The Griewank function minus a level: regular waves on a parabola so wide that many waves can cross the same "
        "level before the parabola itself rises above that level."
    )
    notes = (
        r"Next to the minimum, the expression subtracts values of about the same size, so at a low level it can be "
        r"exactly 0 at several values of $\x$ around the root. So $f$ is computed as $$\frac{\tmp{u}^2}{4000} + 2 "
        r"\sin^2\left(\frac{\tmp{u}}{2}\right) - \param{d}.$$",
        r"The computed form is a sum of 2 terms that are never negative, minus $\param{d}$, so $f$ keeps full "
        r"precision at a low level.",
        r"The function was published to test minimizers. Its lowest value is 0, so without a level it would have no "
        r"sign change.",
        r"The function is the same on both sides of its minimum, so the interval covers only 1 side.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
