"""This formula is the split slope of ``g = sin(0.5*pi*n*x - c)``: a sine whose positive half-waves are scaled up."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import split_slope

from .helpers import is_valid_root_count


class SplitSlopeSineParamConditions(ParamConditionsEnum):
    """`SplitSlopeSineParamConditions` holds the conditions on the parameters of `SplitSlopeSine`."""

    N_IS_ODD_AND_AT_LEAST_3 = r"$\param{n}$ is an odd integer of at least 3"
    W_IS_POSITIVE = r"$\param{w} > 0$"


class SplitSlopeSine(Formula):
    """`SplitSlopeSine` is ``(1 + w)*g`` for a positive ``g`` and ``g`` otherwise, on ``[-1, 1]``.

    ``g`` is ``sin(0.5*pi*n*x - c)``.

    ``n`` is the number of roots in the interval, an odd whole number of at least 3. At each root the slope on the side
    where ``g`` is positive is ``1 + w`` times the slope on the other side.

    ``w`` is the excess slope, any value above 0. At a small ``w`` the function is nearly the plain sine; at a large
    ``w`` its negative half-waves are nearly flat compared with its positive ones.

    ``c`` is the phase, so it shifts x by ``2/(pi*n)`` per unit of ``c``.
    """

    number = (3, 1, 2, 1)
    name = "Split slope - sine"
    stable_id = "c41xu6qj"
    param_names = ("n", "w")
    param_conditions = (SplitSlopeSineParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, w: float) -> float:
        """Evaluate the split slope of ``g = sin(0.5*pi*n*x - c)``."""
        return split_slope(math.sin(0.5 * math.pi * n * x - c), slope_neg=1.0, slope_pos=1.0 + w)

    def interval_bounds(self, n: float, w: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that combines odd values of ``n`` with ``w`` from 10^-8 to 10^8.

        ``n`` takes only the odd integer just above each power of 2 from 2^1 to 2^7, because ``n`` changes the core
        solver configs' evaluation counts little. Below ``w = 10^-4`` the counts no longer change, but the sweep goes on
        to 10^-8, so that it reaches as many decades below 1 as above it.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 7.0, 1.0, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("w", -8.0, 8.0, 0.5, ParamNotation.POW10),
                ),
                summary=(
                    "Nearly a plain sine, up to one whose negative half-waves are almost flat compared with its "
                    "positive ones. The more the half-waves differ, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, w: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SplitSlopeSineParamConditions
        if not is_valid_root_count(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_ODD_AND_AT_LEAST_3)
        elif not w > 0.0:
            return ParamTupleValidity.new_invalid(conditions.W_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 3.0, "w": 1.0}, x=1.0 / 3.0, c=0.0, expected=2.0),  # a positive maximum
        FormulaTestCase.value(params={"n": 3.0, "w": 1.0}, x=-1.0 / 3.0, c=0.0, expected=-1.0),  # a negative minimum
        FormulaTestCase.value(params={"n": 3.0, "w": 1.0}, x=1.0, c=0.0, expected=-1.0),  # the upper bound, a minimum
        FormulaTestCase.value(params={"n": 3.0, "w": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root at 0
        # c moves the root at 0 to x = 2*c/(pi*n)
        FormulaTestCase.value(params={"n": 3.0, "w": 1.0}, x=1.0 / 3.0, c=0.5 * math.pi, expected=0.0, atol=1e-15),
        FormulaTestCase.invalid(params={"n": 1.0, "w": 1.0}),
        FormulaTestCase.invalid(params={"n": 4.0, "w": 1.0}),
        FormulaTestCase.invalid(params={"n": 3.5, "w": 1.0}),
        FormulaTestCase.invalid(params={"n": 3.0, "w": 0.0}),
        FormulaTestCase.interval_bounds(params={"n": 3.0, "w": 1.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SplitSlopeSinePresentation(FormulaPresentation, formula=SplitSlopeSine):
    """This class declares what a reader sees of `SplitSlopeSine`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of roots in the interval."),
        ParamPresentation(
            "w",
            latex_symbol="w",
            meaning=(
                r"The excess slope where $\tmp{g}$ is positive: the function is $1 + \param{w}$ times $\tmp{g}$ "
                r"there."
            ),
        ),
    )
    definitions = ((r"\tmp{g}", r"\sin\left(\frac{\pi}{2} \param{n} \x - \c\right)"),)
    expression = r"\splitslope{\tmp{g}}{1}{1 + \param{w}}"
    interval = "[-1, 1]"
    summary = "A sine whose positive half-waves are scaled up, so that each root has a steeper side and a flatter side."
    notes = (
        r"Scaling up the negative half-waves gives the mirror image, with $\x$, $f$ and $\c$ negated, so "
        r"$\param{w}$ is positive.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda n: 2.0 / (math.pi * n))
