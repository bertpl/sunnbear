"""This formula is the Rastrigin function in 1 dimension minus a level: high, regular waves on a parabola."""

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


class RastriginFunctionParamConditions(ParamConditionsEnum):
    """`RastriginFunctionParamConditions` holds the conditions on the parameters of `RastriginFunction`."""

    D_IS_POSITIVE = r"$\param{d} > 0$"
    B_IS_POSITIVE = r"$\param{b} > 0$"
    FUNCTION_IS_POSITIVE_AT_UPPER_BOUND = r"$f(\param{b}, 0) > 0$, so that $f$ changes sign on the interval"


class RastriginFunction(Formula):
    """`RastriginFunction` is ``F(x - c) - d`` on ``[0, b]``, with the Rastrigin function ``F`` in 1 dimension.

    ``F(u) = u^2 - 10*cos(2*pi*u) + 10`` has waves of height 20 and period 1 on the parabola ``u^2``. ``F`` is 0 at 0,
    its smooth minimum, and positive everywhere else.

    - ``d`` is the level, above 0. Below about 1, it has 1 root. The number of roots grows with the level, to 9 just
      below ``d = 20``, the height of the waves, and then falls.
    - ``b`` is the upper bound of the interval. A tuple is valid only when ``F(b)`` lies above ``d``.

    ``c`` shifts x, so the minimum lies at ``x = c``.

    References:
        - Rastrigin, L. A. (1974). Systems of Extremal Control. Nauka, Moscow (in Russian).
        - Mühlenbein, H., Schomisch, M., & Born, J. (1991). The parallel genetic algorithm as function optimizer.
          Parallel Computing 17(6-7), 619-632. https://doi.org/10.1016/S0167-8191(05)80052-3
    """

    number = (2, 15, 5)
    name = "Rastrigin function"
    stable_id = "oxcceini"
    param_names = ("d", "b")
    param_conditions = (RastriginFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, b: float) -> float:
        """Evaluate ``F(x - c) - d``, with ``F`` as a sum of 2 squares: ``1 - cos(2*pi*u)`` equals ``2*sin(pi*u)^2``."""
        u = x - c
        return u * u + 20.0 * math.sin(math.pi * u) ** 2 - d

    def interval_bounds(self, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: next to the minimum, between high waves, and waves in a small part of the interval.

        - Next to the minimum: ``d`` from 2^-20 to 1/2, where the level has 1 root. The test problems are the hardest at
          ``b`` of about 2^18, so ``b`` stops at 2^20.
        - Between high waves: ``d`` from 2 to 20, the height of the waves, and ``b`` from 0.5 to 5.5, so that the waves
          fill the interval.
        - Waves in a small part of the interval: ``d`` from 1 to 2^5, with 3 to 9 roots, and ``b`` up to 2^28.

          - The test problems get harder up to that upper bound. In a wider interval, the solver's tolerance, a fixed
            fraction of the interval's width, is no longer small beside the waves, and they get easier again.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 20.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The root lies close to the smooth minimum, on the flank of the first wave. The closer to the "
                    "minimum, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", 2.0, 20.0, 2.0), ParamAxis("b", 0.5, 5.5, 0.5)),
                summary="The interval holds at most a few high waves, and some or all of them cross the level.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", 0.0, 5.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", 3.0, 28.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The function crosses the level at a few waves near the lower bound, and the parabola dominates "
                    "the rest of the interval. The wider the interval, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = RastriginFunctionParamConditions
        if not d > 0.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_POSITIVE)
        elif not b > 0.0:
            return ParamTupleValidity.new_invalid(conditions.B_IS_POSITIVE)
        elif not self._has_opposite_signs_at_bounds(d, b):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_POSITIVE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.5, "b": 4.0}, x=0.0, c=0.0, expected=-0.5),  # the minimum
        FormulaTestCase.value(params={"d": 0.5, "b": 4.0}, x=3.0, c=0.0, expected=8.5),  # at an integer, F is u^2
        FormulaTestCase.value(params={"d": 0.5, "b": 4.0}, x=1.5, c=0.0, expected=21.75),  # near the top of a wave
        # c moves the minimum to x = 0.5, and F is even
        FormulaTestCase.value(params={"d": 0.5, "b": 4.0}, x=0.0, c=0.5, expected=19.75),
        FormulaTestCase.invalid(params={"d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"d": 0.5, "b": -4.0}),
        FormulaTestCase.invalid(params={"d": 18.0, "b": 4.0}),  # F(4) is 16
        FormulaTestCase.interval_bounds(params={"d": 0.5, "b": 4.0}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RastriginFunctionPresentation(FormulaPresentation, formula=RastriginFunction):
    """This class declares what a reader sees of `RastriginFunction`."""

    param_presentations = (
        ParamPresentation("d", latex_symbol="d", meaning="The level, which sets the number of roots."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^2 - 10 \cos(2 \pi \tmp{u}) + 10 - \param{d}"
    interval = r"[0, \param{b}]"
    summary = (
        "The Rastrigin function minus a level: high, regular waves on a steep parabola. A level has only a few "
        "roots, and a low level has 1 root, close to the smooth minimum."
    )
    notes = (
        r"Next to the minimum, the expression subtracts values of about the same size, so at a low level it can be "
        r"exactly 0 at several values of $\x$ around the root. So $f$ is computed as $$\tmp{u}^2 + 20 \sin^2(\pi "
        r"\tmp{u}) - \param{d}.$$",
        r"The computed form is a sum of 2 terms that are never negative, minus $\param{d}$, so $f$ keeps full "
        r"precision at a low level.",
        r"The function was published to test minimizers. Its lowest value is 0, so without a level it would have no "
        r"sign change.",
        r"The function is the same on both sides of its minimum, so the interval covers only 1 side.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
