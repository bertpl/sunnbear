"""This formula is the Ackley function in 1 dimension minus a level: waves on a trend with a cusp and a flat end."""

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


class AckleyFunctionParamConditions(ParamConditionsEnum):
    """`AckleyFunctionParamConditions` holds the conditions on the parameters of `AckleyFunction`."""

    D_IS_POSITIVE = r"$\param{d} > 0$"
    B_IS_POSITIVE = r"$\param{b} > 0$"
    FUNCTION_IS_POSITIVE_AT_UPPER_BOUND = r"$f(\param{b}, 0) > 0$, so that $f$ changes sign on the interval"


class AckleyFunction(Formula):
    """`AckleyFunction` is ``F(x - c) - d`` on ``[0, b]``, with the Ackley function ``F`` in 1 dimension.

    ``F(u) = -20*exp(-0.2*abs(u)) - exp(cos(2*pi*u)) + 20 + e`` is the sum of 2 parts:

    - the trend ``20*(1 - exp(-0.2*abs(u)))``, which rises from a sharp cusp at 0 and flattens out toward 20;
    - waves of period 1, whose values lie between 0 and ``e - 1/e``, about 2.35.

    ``F`` is 0 at 0 and positive everywhere else.

    - ``d`` is the level, above 0:

      - up to about 2, it has 1 root;
      - between about 2 and 20, the number of roots grows with the level, though not steadily, and reaches 17 at
        ``d = 19.5``;
      - from 20 to about 22.35, the largest value that ``F`` approaches, every wave far enough from the cusp crosses the
        level, so the interval sets the number of roots.

    - ``b`` is the upper bound of the interval. A tuple is valid only when ``F(b)`` lies above ``d``.

    ``c`` shifts x, so the cusp lies at ``x = c``.

    References:
        - Ackley, D. H. (1987). A Connectionist Machine for Genetic Hillclimbing. Kluwer Academic Publishers.
          https://doi.org/10.1007/978-1-4613-1997-9
    """

    number = (2, 15, 1)
    name = "Ackley function"
    stable_id = "kkura03j"
    param_names = ("d", "b")
    param_conditions = (AckleyFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, b: float) -> float:
        """Evaluate ``F(x - c) - d``, with ``F`` as a sum of 2 terms that are never negative.

        ``e - exp(cos(2*pi*u))`` equals ``-e*expm1(-2*sin(pi*u)^2)``, because ``cos(2*pi*u) - 1`` equals
        ``-2*sin(pi*u)^2``.
        """
        u = x - c
        trend = -20.0 * math.expm1(-0.2 * abs(u))
        waves = -math.e * math.expm1(-2.0 * math.sin(math.pi * u) ** 2)
        return trend + waves - d

    def interval_bounds(self, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes, in order of increasing level: next to the cusp, on the rising waves and on the flat end.

        - Next to the cusp: ``d`` from 2^-16 to 2, where the level has 1 root. At 2^-19 and below, the c-range is
          narrower than validation accepts. Beyond ``b = 2^20``, the test problems hardly get harder.
        - On the rising waves: ``d`` from 4 to 19.5. These levels lie on the trend, below its limit of 20, and have 1 to
          17 roots.
        - On the flat end: ``d`` from 20.5 to 22, where the waves up to the upper bound cross the level.

          - The recipe leaves out ``d = 20``: the bottoms of the later waves touch that level almost exactly, and
            rounding would decide whether f is 0 there.
          - The upper bound grows by a factor of 2^0.2 per step, and a tuple whose upper bound lies too close to the
            bottom of a wave is invalid.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -16.0, 1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 20.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The root lies right of the cusp, anywhere between extremely close to the cusp and partway up the "
                    "first wave. A wider interval makes the test problems somewhat harder."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", 4.0, 19.5, 0.25), ParamAxis("b", 4.0, 30.0, 1.0, ParamNotation.POW2)),
                n_tuples=150,
                summary=(
                    "The level lies on the rising trend, where 1 or more waves cross it. The wider the interval, the "
                    "harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", 20.5, 22.0, 0.1), ParamAxis("b", 4.0, 30.0, 0.2, ParamNotation.POW2)),
                n_tuples=120,
                summary=(
                    "The level lies above the height at which the trend flattens out, so every wave far enough from "
                    "the cusp crosses it. The wider the interval, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = AckleyFunctionParamConditions
        if not d > 0.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_POSITIVE)
        elif not b > 0.0:
            return ParamTupleValidity.new_invalid(conditions.B_IS_POSITIVE)
        elif not self._has_opposite_signs_at_bounds(d, b):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_POSITIVE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 1.0, "b": 4.0}, x=0.0, c=0.0, expected=-1.0),  # the cusp
        # at an integer, the waves are 0
        FormulaTestCase.value(params={"d": 1.0, "b": 4.0}, x=3.0, c=0.0, expected=19.0 - 20.0 * math.exp(-0.6)),
        # at a half-integer, cos(2*pi*u) is -1
        FormulaTestCase.value(
            params={"d": 1.0, "b": 4.0},
            x=2.5,
            c=0.0,
            expected=19.0 - 20.0 * math.exp(-0.5) + math.e - math.exp(-1.0),
        ),
        # c moves the cusp to x = 0.5, and F is even
        FormulaTestCase.value(
            params={"d": 1.0, "b": 4.0},
            x=0.0,
            c=0.5,
            expected=19.0 - 20.0 * math.exp(-0.1) + math.e - math.exp(-1.0),
        ),
        FormulaTestCase.invalid(params={"d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"d": 1.0, "b": -4.0}),
        FormulaTestCase.invalid(params={"d": 12.0, "b": 4.0}),  # F(4) is about 11
        FormulaTestCase.interval_bounds(params={"d": 1.0, "b": 4.0}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AckleyFunctionPresentation(FormulaPresentation, formula=AckleyFunction):
    """This class declares what a reader sees of `AckleyFunction`."""

    param_presentations = (
        ParamPresentation("d", latex_symbol="d", meaning="The level, which sets the number of roots."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"-20 e^{-0.2 |\tmp{u}|} - e^{\cos(2 \pi \tmp{u})} + 20 + e - \param{d}"
    interval = r"[0, \param{b}]"
    summary = (
        "The Ackley function minus a level: regular waves on a trend that rises from a sharp cusp and then flattens "
        "out. A low level has 1 root, and a level above the flat end has roots in every wave far enough from the cusp."
    )
    notes = (
        r"Next to the cusp, the expression subtracts values of about the same size, which loses precision. So $f$ is "
        r"computed as $$20 \left(1 - e^{-0.2 |\tmp{u}|}\right) + e \left(1 - e^{-2 \sin^2(\pi \tmp{u})}\right) - "
        r"\param{d}.$$",
        r"The computed form is a sum of 2 terms that are never negative, minus $\param{d}$. Each factor $1 - e^{-t}$ "
        r"is computed with $\operatorname{expm1}$, so that $f$ keeps full precision at a low level.",
        r"The function was published to test minimizers. Its lowest value is 0, at the cusp, so without a level it "
        r"would have no sign change.",
        r"The function is the same on both sides of its cusp, so the interval covers only 1 side.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
