"""This formula is the logarithm next to its singularity at 0, ``2*log(x)/log(1/d) + 1 + c``."""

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


class LogarithmParamConditions(ParamConditionsEnum):
    """`LogarithmParamConditions` holds the conditions on the parameters of `Logarithm`."""

    D_IS_BETWEEN_0_AND_1 = r"$0 < \param{d} < 1$"


class Logarithm(Formula):
    """`Logarithm` is ``2*log(x)/log(1/d) + 1 + c`` on ``[d, 1]``.

    ``log`` has a singularity at 0. ``d`` is the distance from the singularity to the lower bound of the interval, and
    lies between 0 and 1.

    For a ``d`` close to 1 the function is close to a line, and for a small ``d`` the function is steep next to the
    lower bound and flat over most of the interval.

    At ``c = 0``, the division by ``log(1/d)`` makes the function -1 at the lower bound and 1 at the upper bound, for
    every ``d``, so that every candidate has the same c-range.

    ``c`` adds to the function value, so the root lies at ``x = d^((1 + c)/2)``: at ``sqrt(d)`` for ``c = 0``, and
    closer to the singularity for a larger ``c``.

    References:
        - NIST Digital Library of Mathematical Functions, §4.2, for the definition. https://dlmf.nist.gov/4.2
    """

    number = (2, 4, 2)
    name = "Logarithm"
    stable_id = "llglhpa8"
    param_names = ("d",)
    param_conditions = (LogarithmParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float) -> float:
        """Evaluate ``2*log(x)/log(1/d) + 1 + c``."""
        return 2.0 * math.log(x) / math.log(1.0 / d) + 1.0 + c

    def interval_bounds(self, d: float) -> tuple[float, float]:
        """Return the interval ``[d, 1]``."""
        return (d, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps ``d`` from 10^-15 to 10^-0.1."""
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", -15.0, -0.1, 0.1, ParamNotation.POW10),),
                summary=(
                    "From nearly a straight line to a curve that is extremely steep next to the lower bound and flat "
                    "elsewhere. Test problems get harder as the lower bound gets closer to 0."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogarithmParamConditions
        if not 0.0 < d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_BETWEEN_0_AND_1)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.01}, x=0.1, c=0.0, expected=0.0),  # the root at c = 0, at sqrt(d)
        FormulaTestCase.value(params={"d": 0.01}, x=0.01, c=0.0, expected=-1.0),
        FormulaTestCase.value(params={"d": 0.01}, x=1.0, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"d": 0.01}, x=0.01, c=0.2, expected=-0.8),  # c adds to the value
        FormulaTestCase.value(params={"d": 0.01}, x=0.01**0.6, c=0.2, expected=0.0),  # the root, at d^((1 + c)/2)
        FormulaTestCase.invalid(params={"d": 0.0}),
        FormulaTestCase.invalid(params={"d": 1.0}),
        FormulaTestCase.interval_bounds(params={"d": 0.01}, expected=(0.01, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogarithmPresentation(FormulaPresentation, formula=Logarithm):
    """This class declares what a reader sees of `Logarithm`."""

    param_presentations = (ParamPresentation("d", latex_symbol="d"),)
    expression = r"\frac{2 \ln(\x)}{\ln(1 / \param{d})} + 1 + \c"
    interval = r"[\param{d}, 1]"
    summary = (
        r"The logarithm, steep next to the lower bound and flat over most of the interval for a small "
        r"$\param{d}$."
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
