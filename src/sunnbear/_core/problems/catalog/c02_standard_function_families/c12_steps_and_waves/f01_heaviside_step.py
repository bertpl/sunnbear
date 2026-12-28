"""This formula is the Heaviside step ``H(x - c) - d``, whose sign changes at the step, where it has no root."""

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


class HeavisideStepParamConditions(ParamConditionsEnum):
    """`HeavisideStepParamConditions` holds the conditions on the parameters of `HeavisideStep`."""

    D_IS_IN_RANGE = r"$0 < \param{d} \le \frac{1}{2}$"


class HeavisideStep(Formula):
    """`HeavisideStep` is ``H(x - c) - d`` on ``[-1, 1]``, with the Heaviside step ``H``: 1 above 0, and 0 at and below.

    The function is ``-d`` up to the step and ``1 - d`` beyond it, so it takes no value 0: its sign changes at the
    step, where it has no root, and bisection converges to the step.

    ``d`` lies between 0 and 1/2. A secant through the 2 bounds crosses 0 at the fraction ``d`` of the interval, so
    ``d`` sets how far from the step an interpolating solver's first estimate lands.

    ``d`` and ``1 - d`` give mirror
    images of each other, with x, f and ``c`` negated, so ``d`` stays at or below 1/2. At ``d = 1/2`` the function is
    half the sign function, apart from its value at the step.

    A step has no scale of x, so the interval stays ``[-1, 1]``.

    ``c`` shifts x, so the step lies at ``x = c``.

    References:
        - NIST Digital Library of Mathematical Functions, §1.16(iv), for the definition. https://dlmf.nist.gov/1.16.iv
    """

    number = (2, 12, 1)
    name = "Heaviside step"
    stable_id = "kmja1jd6"
    param_names = ("d",)
    param_conditions = (HeavisideStepParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float) -> float:
        """Evaluate ``H(x - c) - d``."""
        if x > c:
            return 1.0 - d
        else:
            return -d

    def interval_bounds(self, d: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of ``d`` from 2^-16 to 2^-1.

        Below 2^-16 the core solver configs spend about as many evaluations at every ``d``, so the sweep ends there.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", -16.0, -1.0, 0.1, ParamNotation.POW2),),
                summary=(
                    "A single jump between 2 levels, which range from a pair equally far from 0 to a pair with one "
                    "level extremely close to it. The closer that level is to 0, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = HeavisideStepParamConditions
        if not 0.0 < d <= 0.5:
            return ParamTupleValidity.new_invalid(conditions.D_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.25}, x=0.5, c=0.0, expected=0.75),  # beyond the step
        FormulaTestCase.value(params={"d": 0.25}, x=-0.5, c=0.0, expected=-0.25),  # up to the step
        FormulaTestCase.value(params={"d": 0.25}, x=0.3, c=0.3, expected=-0.25),  # at the step, H(0) = 0
        FormulaTestCase.value(params={"d": 0.5}, x=0.2, c=0.3, expected=-0.5),  # c moves the step to x = c
        FormulaTestCase.invalid(params={"d": 0.0}),
        FormulaTestCase.invalid(params={"d": 0.75}),
        FormulaTestCase.interval_bounds(params={"d": 0.25}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class HeavisideStepPresentation(FormulaPresentation, formula=HeavisideStep):
    """This class declares what a reader sees of `HeavisideStep`."""

    param_presentations = (
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The distance of the lower level below 0; the upper level lies at $1 - \param{d}$.",
        ),
    )
    expression = (
        r"\begin{cases} "
        r"1 - \param{d} & \text{if } \x > \c \\ "
        r"-\param{d} & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = "The Heaviside step, which changes sign at the step, where it has no root, between 2 levels."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
