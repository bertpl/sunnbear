"""This formula is the inverse sine between the edges of its domain, ``asin(x)/asin(1 - d) + c``."""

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


class InverseSineParamConditions(ParamConditionsEnum):
    """`InverseSineParamConditions` holds the conditions on the parameters of `InverseSine`."""

    D_IS_IN_RANGE = r"$0 \le \param{d} < 1$"


class InverseSine(Formula):
    """`InverseSine` is ``asin(x)/asin(1 - d) + c`` on ``[-(1 - d), 1 - d]``.

    ``asin`` is finite on its whole domain ``[-1, 1]``, and its slope is infinite at both edges: next to 1,
    ``asin(1 - t)`` is about ``pi/2 - sqrt(2*t)``.

    ``d`` is the distance from each edge of the domain to the nearest bound, at least 0 and below 1. At ``d = 0`` the
    interval is the whole domain, with the infinite slope at both bounds; for a ``d`` close to 1 the function is close
    to a line.

    The division by ``asin(1 - d)`` makes the function -1 at the lower bound and 1 at the upper bound at ``c = 0``, for
    every ``d``.

    ``c`` adds to the function value, so the root moves from the inflection point at 0 toward a bound, to
    ``x = -sin(c*asin(1 - d))``. A shift of x would move an edge of the domain into the interval, where ``asin`` is not
    defined.

    References:
        - NIST Digital Library of Mathematical Functions, §4.23, for the definition. https://dlmf.nist.gov/4.23
    """

    number = (2, 5, 6)
    name = "Inverse sine"
    stable_id = "ni2mffaf"
    param_names = ("d",)
    param_conditions = (InverseSineParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float) -> float:
        """Evaluate ``asin(x)/asin(1 - d) + c``."""
        return math.asin(x) / math.asin(1.0 - d) + c

    def interval_bounds(self, d: float) -> tuple[float, float]:
        """Return the interval ``[-(1 - d), 1 - d]``."""
        return (-(1.0 - d), 1.0 - d)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: ``d = 0``, the whole domain, and a sweep of ``d`` from 2^-30 to 2^-0.3.

        A sweep in powers of 2 cannot reach ``d = 0``, so ``d = 0`` has a recipe of its own. The sweep's low end does
        not replace it: for a small ``d`` the function differs from the one at ``d = 0`` by about ``sqrt(2*d)``, still
        about 4e-5 at ``d = 2^-30``.

        At ``d = 2^-0.3`` the interval is about ``[-0.19, 0.19]``, where ``asin`` is close to a line.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", 0.0, 0.0, 1.0),),
                summary=r"The interval is the whole domain of $\arcsin$, so the slope is infinite at both bounds.",
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", -30.0, -0.3, 0.3, ParamNotation.POW2),),
                summary=(
                    r"The interval lies inside the domain of $\arcsin$. The function ranges from nearly a straight "
                    "line to a curve that is very steep next to both bounds, which adds little difficulty."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = InverseSineParamConditions
        if not 0.0 <= d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.0}, x=0.0, c=0.0, expected=0.0),  # the root at c = 0
        FormulaTestCase.value(params={"d": 0.0}, x=1.0, c=0.0, expected=1.0),  # the edge of the domain
        FormulaTestCase.value(params={"d": 0.0}, x=-1.0, c=0.2, expected=-0.8),  # c adds to the value
        FormulaTestCase.value(params={"d": 0.25}, x=-math.sin(0.5 * math.asin(0.75)), c=0.5, expected=0.0),
        FormulaTestCase.invalid(params={"d": -0.1}),
        FormulaTestCase.invalid(params={"d": 1.0}),
        FormulaTestCase.interval_bounds(params={"d": 0.25}, expected=(-0.75, 0.75)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class InverseSinePresentation(FormulaPresentation, formula=InverseSine):
    """This class declares what a reader sees of `InverseSine`."""

    param_presentations = (
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The distance from each edge of the domain of $\arcsin$, at $-1$ and $1$, to the nearest bound.",
        ),
    )
    expression = r"\frac{\arcsin(\x)}{\arcsin(1 - \param{d})} + \c"
    interval = r"[-(1 - \param{d}), 1 - \param{d}]"
    summary = (
        r"The inverse sine, steep next to both bounds for a small $\param{d}$, because both bounds then lie close "
        r"to the edges of its domain, where its slope is infinite."
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
