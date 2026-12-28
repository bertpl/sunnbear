"""This formula is the Gramacy-Lee function minus a level: ripples that get lower with x, on a steep quartic."""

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
from sunnbear._core.utils.math_functions import sinc


class GramacyLeeFunctionParamConditions(ParamConditionsEnum):
    """`GramacyLeeFunctionParamConditions` holds the conditions on the parameters of `GramacyLeeFunction`."""

    BOUNDS_ARE_NOT_NEGATIVE_AND_ORDERED = r"$0 \le \param{a} < \param{b}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f(\param{a}, 0)$ and $f(\param{b}, 0)$ have opposite signs"


class GramacyLeeFunction(Formula):
    """`GramacyLeeFunction` is ``F(x - c) - d`` on ``[a, b]``, with the Gramacy-Lee function ``F``.

    ``F(u) = sin(10*pi*u)/(2*u) + (u - 1)^4`` has ripples of period 1/5, whose height falls as ``1/u``, on a quartic
    that is flat around ``u = 1`` and then rises steeply. Its usual interval is ``[0.5, 2.5]``.

    - ``d`` is the level. On an interval that starts at 0.5, a level inside the ripples has up to 13 roots, and nearly
      every level above them has 1 root, on the quartic rise.
    - ``a`` and ``b`` are the bounds of the interval, and ``a`` is at least 0. A tuple is valid only when f has opposite
      signs at the 2 bounds, at ``c = 0``.

    ``c`` shifts x, so the ripples and the rise move together.

    References:
        - Gramacy, R. B., & Lee, H. K. H. (2012). Cases for the nugget in modeling computer experiments. Statistics and
          Computing 22(3), 713-722. https://doi.org/10.1007/s11222-010-9224-x
    """

    number = (2, 15, 4)
    name = "Gramacy-Lee function"
    stable_id = "iyyewpo9"
    param_names = ("d", "a", "b")
    param_conditions = (GramacyLeeFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, a: float, b: float) -> float:
        """Evaluate ``F(x - c) - d``; ``sin(10*pi*u)/(2*u)`` equals ``5*pi*sinc(10*u)``, which is ``5*pi`` at 0."""
        u = x - c
        return 5.0 * math.pi * sinc(10.0 * u) + (u - 1.0) ** 4 - d

    def interval_bounds(self, d: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the usual interval, intervals from the bottom of a ripple, and ones far up the quartic.

        - The usual interval: ``[0.5, 2.5]``, with ``d`` from 0.1 to 5, close to the value 5.06 at the upper bound.
        - From the bottom of a ripple: ``a = 0.55``, where the function is -0.87, so that ``d`` can go down to -0.8.
        - Far up the quartic: ``b`` from 4 to 2^28.

          - The test problems get harder up to that upper bound. In a wider interval, the solver's tolerance, a fixed
            fraction of the interval's width, is no longer small beside the ripples, and they get easier again.

        No recipe starts close to 0: the function is close to a sinc function there, which `NormalizedSincFunction`
        covers.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", 0.1, 5.0, 0.1), ParamAxis("a", 0.5, 0.5, 1.0), ParamAxis("b", 2.5, 2.5, 1.0)),
                summary=(
                    "The interval is the function's usual one, with levels from the ripples to near the top of the "
                    "quartic rise."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", -0.8, 2.0, 0.1), ParamAxis("a", 0.55, 0.55, 1.0), ParamAxis("b", 2.5, 4.0, 0.5)),
                summary=(
                    "The interval starts at the bottom of a ripple, with levels from just above that ripple's bottom "
                    "to above all ripples."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", 0.1, 2.5, 0.1),
                    ParamAxis("a", 0.5, 0.5, 1.0),
                    ParamAxis("b", 2.0, 28.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The upper bound lies far to extremely far up the quartic rise. The higher the upper bound, the "
                    "harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GramacyLeeFunctionParamConditions
        if not 0.0 <= a < b:
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_ARE_NOT_NEGATIVE_AND_ORDERED)
        elif not self._has_opposite_signs_at_bounds(d, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.5, "a": 0.5, "b": 2.5}, x=0.5, c=0.0, expected=-0.4375),  # the sine is 0
        FormulaTestCase.value(params={"d": 0.5, "a": 0.5, "b": 2.5}, x=2.5, c=0.0, expected=4.5625),
        # sin(12.5*pi) = 1
        FormulaTestCase.value(params={"d": 0.5, "a": 0.5, "b": 2.5}, x=1.25, c=0.0, expected=0.25**4 - 0.1),
        FormulaTestCase.value(params={"d": 0.5, "a": 0.5, "b": 2.5}, x=1.5, c=0.25, expected=0.25**4 - 0.1),
        # at u = 0, the quotient takes its limit 5*pi
        FormulaTestCase.value(params={"d": 0.5, "a": 0.0, "b": 1.5}, x=0.0, c=0.0, expected=5.0 * math.pi + 0.5),
        FormulaTestCase.invalid(params={"d": 0.5, "a": -0.5, "b": 2.5}),
        FormulaTestCase.invalid(params={"d": 0.5, "a": 2.5, "b": 0.5}),
        FormulaTestCase.invalid(params={"d": 6.0, "a": 0.5, "b": 2.5}),  # above the values at both bounds
        FormulaTestCase.interval_bounds(params={"d": 0.5, "a": 0.5, "b": 2.5}, expected=(0.5, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GramacyLeeFunctionPresentation(FormulaPresentation, formula=GramacyLeeFunction):
    """This class declares what a reader sees of `GramacyLeeFunction`."""

    param_presentations = (
        ParamPresentation("d", latex_symbol="d", meaning="The level."),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\frac{\sin(10 \pi \tmp{u})}{2 \tmp{u}} + (\tmp{u} - 1)^4 - \param{d}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Gramacy-Lee function minus a level: ripples that get lower along the interval, on a quartic with a steep "
        "rise. A level inside the ripples can have many roots, and nearly every level above them has 1."
    )
    notes = (
        r"The quotient is computed as $5 \pi \operatorname{sinc}(10 \tmp{u})$, with "
        r"$\operatorname{sinc}(t) = \frac{\sin(\pi t)}{\pi t}$, so that it takes its limit $5 \pi$ at $\tmp{u} = 0$.",
        "The function was published as an example for models of computer experiments, and is also used to test "
        "minimizers. Its usual interval is $[0.5, 2.5]$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
