"""This formula is the Daubechies D4 scaling function minus a level, ``phi(x - c) - d``."""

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
from sunnbear._core.utils.math_functions import daubechies_d4_scaling_function

from .helpers import SCALING_FUNCTION_EVALUATION_NOTE, SCALING_FUNCTION_NOTE


class DaubechiesD4ScalingFunctionParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `DaubechiesD4ScalingFunction`."""

    A_IS_BELOW_B = r"$\param{a} < \param{b}$"
    LEVEL_LIES_BETWEEN_VALUES_AT_BOUNDS = (
        r"$\param{d}$ lies strictly between $\varphi(\param{a})$ and $\varphi(\param{b})$, so that $f$ has opposite "
        r"signs at the 2 bounds at $\c = 0$"
    )


class DaubechiesD4ScalingFunction(Formula):
    """`DaubechiesD4ScalingFunction` is ``phi(x - c) - d`` on ``[a, b]``; ``phi`` is the Daubechies D4 scaling function.

    ``phi`` rises from 0 at 0 to its peak ``(1 + sqrt(3))/2``, about 1.366, at 1. It then falls to its minimum
    ``(1 - sqrt(3))/2``, about -0.366, at 2, rises again, and is exactly 0 from 3 on.

    ``phi`` is continuous but rough: its Hölder exponent is ``2 - log2(1 + sqrt(3))``, about 0.55, so its graph looks
    jagged at every scale. At a few levels, f therefore crosses 0 at several x-values that lie close together.

    - ``d`` is the level.
    - ``a`` and ``b`` are the bounds of the interval. A tuple is valid only when ``d`` lies strictly between ``phi(a)``
      and ``phi(b)``, so that f has opposite signs at the bounds at ``c = 0``.

    ``c`` shifts x, so the roots at ``c = 0`` move by ``c``.

    References:
        - Daubechies, I. (1988). Orthonormal bases of compactly supported wavelets. Communications on Pure and Applied
          Mathematics 41(7), 909-996. https://doi.org/10.1002/cpa.3160410705
        - Daubechies, I. and Lagarias, J. C. (1992). Two-scale difference equations II. Local regularity, infinite
          products of matrices and fractals. SIAM Journal on Mathematical Analysis 23(4), 1031-1079, for the Hölder
          exponent. https://doi.org/10.1137/0523059
    """

    number = (2, 13, 2)
    name = "Daubechies D4 scaling function"
    stable_id = "tdbbpthh"
    param_names = ("d", "a", "b")
    param_conditions = (DaubechiesD4ScalingFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, a: float, b: float) -> float:
        """Evaluate ``phi(x - c) - d``."""
        return daubechies_d4_scaling_function(x - c) - d

    def interval_bounds(self, d: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: the root on the rise to the peak, and the root on the fall from it.

        Both take the levels from 0.05 to 1.35, just below the peak, in steps of 0.05.

        - The rise: from ``a = 0`` to ``b`` = 0.9 or 1, just before the peak or at it. At ``b = 0.9``,
          `check_param_tuple_validity` rejects the highest levels, which lie above ``phi(0.9)``.
        - The fall: 130 pairs of ``d`` and ``b``, with ``b`` from 2 to 2^30, at ``a = 1``, the peak.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 0.05, 1.35, 0.05),
                    ParamAxis("a", 0.0, 0.0, 1.0),
                    ParamAxis("b", 0.9, 1.0, 0.1),
                ),
                summary="The root lies on the function's rough rise from 0 to its peak.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", 0.05, 1.35, 0.05),
                    ParamAxis("a", 1.0, 1.0, 1.0),
                    ParamAxis("b", 1.0, 30.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    r"The root lies on the rough fall from the peak. The function is exactly 0 from $\x = 3$ on, and "
                    "the widest intervals end extremely far beyond that x-value."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DaubechiesD4ScalingFunctionParamConditions
        if not a < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_BELOW_B)
        elif not self._has_opposite_signs_at_bounds(d, a, b):
            return ParamTupleValidity.new_invalid(conditions.LEVEL_LIES_BETWEEN_VALUES_AT_BOUNDS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(
            params={"d": 0.5, "a": 0.0, "b": 1.0}, x=1.0, c=0.0, expected=0.5 * math.sqrt(3.0)
        ),  # the peak
        FormulaTestCase.value(params={"d": 0.5, "a": 0.0, "b": 1.0}, x=0.5, c=0.0, expected=0.25 * math.sqrt(3.0)),
        FormulaTestCase.value(params={"d": 0.5, "a": 1.0, "b": 4.0}, x=2.0, c=0.0, expected=-0.5 * math.sqrt(3.0)),
        FormulaTestCase.value(params={"d": 0.5, "a": 1.0, "b": 4.0}, x=4.0, c=0.0, expected=-0.5),  # phi is 0 from 3 on
        FormulaTestCase.value(
            params={"d": 0.5, "a": 0.0, "b": 1.0}, x=0.75, c=0.25, expected=0.25 * math.sqrt(3.0)
        ),  # c shifts the function
        FormulaTestCase.invalid(params={"d": 0.5, "a": 1.0, "b": 0.0}),  # a above b
        FormulaTestCase.invalid(params={"d": 0.5, "a": 1.0, "b": 1.0}),
        FormulaTestCase.invalid(params={"d": 0.5, "a": 0.0, "b": 3.0}),  # below the level at both bounds
        FormulaTestCase.invalid(params={"d": 0.0, "a": 1.0, "b": 4.0}),  # f is 0 at the upper bound
        FormulaTestCase.interval_bounds(params={"d": 0.5, "a": 1.0, "b": 4.0}, expected=(1.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DaubechiesD4ScalingFunctionPresentation(FormulaPresentation, formula=DaubechiesD4ScalingFunction):
    """This class declares what a reader sees of `DaubechiesD4ScalingFunction`."""

    param_presentations = (
        ParamPresentation("d", latex_symbol="d", meaning="The level."),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    expression = r"\varphi(\x - \c) - \param{d}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Daubechies D4 scaling function minus a level. The function is continuous, but its graph looks jagged at "
        "every scale, and it is exactly 0 outside an interval of width 3."
    )
    notes = (
        SCALING_FUNCTION_NOTE,
        SCALING_FUNCTION_EVALUATION_NOTE,
        r"$\varphi$ rises to its peak at $\x = 1$ and falls to its minimum at $\x = 2$. It is rough: its Hölder "
        r"exponent is about 0.55. At a few levels, $f$ therefore has several roots next to each other.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
