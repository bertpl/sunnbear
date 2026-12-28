"""This formula is the tangent between its poles at -1 and 1, ``tan(0.5*pi*x)/tan(0.5*pi*(1 - d)) + c``."""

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


class TangentBetweenPolesParamConditions(ParamConditionsEnum):
    """`TangentBetweenPolesParamConditions` holds the conditions on the parameters of `TangentBetweenPoles`."""

    D_IS_BETWEEN_0_AND_1 = r"$0 < \param{d} < 1$"


class TangentBetweenPoles(Formula):
    """`TangentBetweenPoles` is ``tan(0.5*pi*x)/tan(0.5*pi*(1 - d)) + c`` on ``[-(1 - d), 1 - d]``.

    The scale ``0.5*pi`` puts the zero of the tangent at 0 and the poles on either side of it at -1 and 1. ``d`` is
    the distance from each pole to the nearest bound, between 0 and 1.

    For a ``d`` close to 1 the function is close to a line; for a small ``d`` it is steep next to both bounds and flat
    between them.

    The division by ``tan(0.5*pi*(1 - d))`` makes the function -1 at the lower bound and 1 at the upper bound at
    ``c = 0``, for every ``d``.

    ``c`` adds to the function value, so the root moves from the inflection point at 0 toward a pole, to
    ``x = -(2/pi)*atan(c*tan(0.5*pi*(1 - d)))``. A shift of x would move a pole into the interval, and a scale of x
    would leave the root at 0.

    References:
        - NIST Digital Library of Mathematical Functions, §4.14, for the definition. https://dlmf.nist.gov/4.14
    """

    number = (2, 5, 3)
    name = "Tangent between its poles"
    stable_id = "sp55v5qi"
    param_names = ("d",)
    param_conditions = (TangentBetweenPolesParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float) -> float:
        """Evaluate ``tan(0.5*pi*x)/tan(0.5*pi*(1 - d)) + c``."""
        return math.tan(0.5 * math.pi * x) / math.tan(0.5 * math.pi * (1.0 - d)) + c

    def interval_bounds(self, d: float) -> tuple[float, float]:
        """Return the interval ``[-(1 - d), 1 - d]``."""
        return (-(1.0 - d), 1.0 - d)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps ``d`` from 2^-30 to 2^-0.2.

        At ``d = 2^-0.2`` the interval is about ``[-0.13, 0.13]``, where the tangent is close to a line; at ``d = 1``
        the interval would be empty.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", -30.0, -0.2, 0.2, ParamNotation.POW2),),
                summary=(
                    "From nearly a straight line to a function that is very steep next to both bounds and flat between "
                    "them. Test problems get harder as the bounds get closer to the poles."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = TangentBetweenPolesParamConditions
        if not 0.0 < d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_BETWEEN_0_AND_1)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.25}, x=0.0, c=0.0, expected=0.0),  # the root at c = 0
        FormulaTestCase.value(params={"d": 0.25}, x=0.75, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"d": 0.25}, x=-0.75, c=0.2, expected=-0.8),  # c adds to the value
        FormulaTestCase.value(
            params={"d": 0.25},
            x=-(2.0 / math.pi) * math.atan(0.5 * math.tan(0.375 * math.pi)),
            c=0.5,
            expected=0.0,
        ),
        FormulaTestCase.invalid(params={"d": 0.0}),
        FormulaTestCase.invalid(params={"d": 1.0}),
        FormulaTestCase.interval_bounds(params={"d": 0.25}, expected=(-0.75, 0.75)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class TangentBetweenPolesPresentation(FormulaPresentation, formula=TangentBetweenPoles):
    """This class declares what a reader sees of `TangentBetweenPoles`."""

    param_presentations = (
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The distance from each pole of the tangent, at $-1$ and $1$, to the nearest bound.",
        ),
    )
    expression = r"\frac{\tan\left(\frac{\pi}{2} \x\right)}{\tan\left(\frac{\pi}{2} (1 - \param{d})\right)} + \c"
    interval = r"[-(1 - \param{d}), 1 - \param{d}]"
    summary = (
        r"The tangent between 2 poles just outside the interval, steep next to both bounds for a small $\param{d}$."
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
