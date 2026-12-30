"""This formula is the Riemann zeta function, or ``zeta`` minus a level that it crosses left or right of its pole."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    distance_from_one_and_offset_from_root,
    shifted_or_stretched_offset_from_root_note,
)
from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.double_double import two_sum
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    LOWEST_ABS_VALUE_AWAY_FROM_ROOTS,
    gamma_function,
    hurwitz_zeta_difference,
    offset_from_root,
    riemann_zeta_of_double_double,
)

from .helpers import LOWEST_DISTANCE_OF_BOUND_FROM_POLE, LOWEST_DISTANCE_OF_ROOT_FROM_POLE

# With ``d1`` at `_LOWEST_D1_FROM_POLE` or above, the interval starts at -2 or above, right of the waves that ``zeta``
# has left of -2. Further left, `hurwitz_zeta_difference` also loses accuracy, because the terms of its sum cancel.
_LOWEST_D1_FROM_POLE = -3.0
# At this distance from the pole, ``zeta`` equals its limit 1 in float64, far beyond the root of every valid tuple.
_DISTANCE_FROM_POLE_AT_LIMIT = 1e6


class RiemannZetaFunctionParamConditions(ParamConditionsEnum):
    """`RiemannZetaFunctionParamConditions` holds the conditions on the parameters of `RiemannZetaFunction`."""

    X0_IS_1_OR_NEGATIVE_EVEN_INTEGER = r"$\param{x0}$ is 1 or a negative even integer"
    ROOT_IS_INSIDE_INTERVAL = r"$\param{d1} < \param{d} < \param{d2}$, so that the root lies inside the interval"
    AT_X0_1_INTERVAL_LIES_ON_1_SIDE_OF_POLE = (
        r"for $\param{x0} = 1$, $\param{d1}$, $\param{d}$ and $\param{d2}$ have the same sign, so that the interval "
        r"lies on 1 side of the pole"
    )
    AT_X0_1_ROOT_IS_AWAY_FROM_POLE = (
        r"for $\param{x0} = 1$, $|\param{d}| \ge 2^{-20}$, so that the root lies far enough from the pole for a bound "
        r"to fit between them"
    )
    AT_X0_1_BOUNDS_ARE_AWAY_FROM_POLE = (
        r"for $\param{x0} = 1$, $|\param{d1}| \ge 2^{-30}$ and $|\param{d2}| \ge 2^{-30}$, so that both bounds lie "
        rf"away from the pole, {c_range_too_narrow_reason()}"
    )
    AT_X0_1_INTERVAL_STARTS_RIGHT_OF_WAVES = (
        r"for $\param{x0} = 1$, $\param{d1} \ge -3$, so that the interval starts right of the waves"
    )
    AT_X0_1_FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"for $\param{x0} = 1$ and $\param{d} > 0$, $\zeta(1 + \param{d}) - 1 \ge 2^{-1000}$, so that $f$ stays "
        "nonzero on both sides of the root"
    )
    AT_NEGATIVE_X0_D_IS_0 = r"for $\param{x0} < 0$, $\param{d} = 0$, so that the root is one of the roots of $\zeta$"
    AT_NEGATIVE_X0_INTERVAL_ENDS_LEFT_OF_POLE = (
        r"for $\param{x0} < 0$, $\param{x0} + \param{d2} < 1$, so that the interval ends left of the pole"
    )
    AT_NEGATIVE_X0_BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"for $\param{x0} < 0$, $f$ has opposite signs at the 2 bounds at $\c = 0$, so neither bound is a root of "
        r"$\zeta$"
    )
    AT_NEGATIVE_X0_FUNCTION_VALUES_ARE_WITHIN_LIMIT = (
        r"for $\param{x0} < 0$, $|f| \le 10^{150}$ for every $\c$ of the benchmark, so that $f$ stays far from overflow"
    )


class RiemannZetaFunction(Formula):
    """`RiemannZetaFunction` is ``zeta(u) - zeta(x0 + d)`` for ``x0 = 1``, and ``zeta(u)`` for ``x0 < 0``.

    On the real line, ``zeta`` has its pole at 1:

    - right of the pole, it falls from infinity toward its limit 1, which it approaches as ``1 + 2^-x``;
    - left of the pole, it falls from 0 at -2 toward minus infinity;
    - from -2 leftward, it has a root at every negative even integer, and a wave between each 2 neighboring roots. As x
      goes to minus infinity, the height of the waves grows faster than any exponential, about as
      ``Gamma(1 - x)/(2*pi)^(1 - x)``.

    The parameters are:

    - ``x0`` is the reference point of the root and the bounds: the pole at 1, or a root of ``zeta``.
    - ``d`` is the signed distance from ``x0`` to the root, at ``c = 0``. For ``x0 = 1``, ``d`` sets the level
      ``zeta(1 + d)``, and the sign of ``d`` is the side of the pole on which the interval lies. For ``x0 < 0``, ``d``
      is 0.
    - ``d1`` and ``d2`` are the signed distances from ``x0`` to the lower and the upper bound.

    A tuple is valid only when f has opposite signs at the 2 bounds, and the interval lies on 1 side of the pole. For
    ``x0 = 1``, the root lies at least 2^-20 from the pole, and each bound at least 2^-30.

    For ``x0 < 0``, the interval holds ``x0`` and can hold many other roots. The other conditions limit the function's
    values and, for ``x0 = 1``, keep the interval right of the waves.

    ``c`` moves the root to ``x = x0 + d + c``. ``u`` is x with ``c`` applied:

    - in general, x is shifted. For ``x0 < 0``, f is NaN at and right of the pole, so the calibrated range of ``c``
      keeps the pole outside the interval;
    - for ``x0 = 1``, where ``c`` has the sign of ``d``, x is stretched about the pole instead, so that the pole never
      moves toward the interval.

    The formula computes f without cancellation next to the root:

    - for ``x0 = 1``, `hurwitz_zeta_difference` with ``q = 1``, where the Hurwitz zeta function is ``zeta``, subtracts
      the 2 values term by term in their Euler-Maclaurin sum. That function takes both the distance to the pole and the
      offset from the root, so that f also keeps its precision next to the pole;
    - for ``x0 < 0``, ``zeta(x0)`` is 0, and `riemann_zeta_of_double_double` computes ``zeta(u)`` from the exact sum
      of ``x0`` and the offset ``x - c - x0``, so that f keeps its precision also where that sum would round to ``x0``.

    References:
        - NIST Digital Library of Mathematical Functions, §25.2 for the definition, and §25.4 for the reflection
          formula and the roots at the negative even integers. https://dlmf.nist.gov/25.2
    """

    number = (2, 7, 13, 1)
    name = "Riemann zeta function"
    stable_id = "co01x8tl"
    param_names = ("x0", "d", "d1", "d2")
    param_conditions = (RiemannZetaFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, x0: float, d: float, d1: float, d2: float) -> float:
        """Evaluate ``zeta(u) - zeta(x0 + d)`` for ``x0 = 1``, else ``zeta(u)``, or NaN at and right of the pole."""
        if x0 == 1.0:
            u_minus_1, offset = distance_from_one_and_offset_from_root(x, c, d)
            return hurwitz_zeta_difference(u_minus_1, offset, d, q=1.0)
        else:
            offset = offset_from_root(x, c, x0)
            if x0 + offset >= 1.0:
                return math.nan
            else:
                return riemann_zeta_of_double_double(two_sum(x0, offset))

    def interval_bounds(self, x0: float, d: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[x0 + d1, x0 + d2]``."""
        return (x0 + d1, x0 + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 2 around the roots of ``zeta``, 1 left of the pole, and 2 right of it.

        - A root between 2 waves: ``x0`` at the even integers nearest to ``-2^(1 + 0.5*i)`` for ``i`` from 0 to 14, so
          from -2 to -256, with both bounds 0 to 2 from it.

          A bound at the distance 0 lies on the root and is not valid, and a bound at the distance 2 is valid only where
          it does not lie on the next root. The tuples with a wave higher than `HIGHEST_ABS_FUNCTION_VALUE` in the
          interval are not valid either.
        - Many roots across the waves: ``x0 = -2``, with ``d1`` from -120 to -0.5, and ``d2`` from 0.1 to 3. At
          ``d2 = 3``, the upper bound lies on the pole and is not valid.
        - Left of the pole: ``d`` from -1 to -2^-20, with ``d1`` from -3 to -1, and ``d2`` from -1/8 to -2^-30.
        - Right of the pole, next to it: ``d`` from 2^-20 to 1/2, with ``d1`` from 2^-30 to 1/4, and ``d2`` from 1 to
          2^40.
        - On the flat tail: ``d`` from 1 to 2^9, with ``d1`` from 2^-10 to 1/2, and ``d2`` from 2^9 to 2^40. ``d`` stops
          at 2^9, because a larger ``d`` hardly changes the difficulty.
        """
        no_level_axis = ParamAxis("d", 0.0, 0.0, 1.0)
        at_pole_axis = ParamAxis("x0", 1.0, 1.0, 1.0)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("x0", 1.0, 8.0, 0.5, ParamNotation.NEG_POW2, ParamRounding.NEAREST_EVEN_INTEGER),
                    no_level_axis,
                    ParamAxis("d1", -2.0, 0.0, 0.5),
                    ParamAxis("d2", 0.0, 2.0, 0.5),
                ),
                summary=(
                    "The root is a root of $\\zeta$ itself, between 2 waves. From $-8$ leftward, test problems get "
                    "harder, because the wave left of the root increasingly outgrows the one on its right."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("x0", -2.0, -2.0, 1.0),
                    no_level_axis,
                    ParamAxis("d1", -120.0, -0.5, 0.5),
                    ParamAxis("d2", 0.1, 3.0, 0.1),
                ),
                n_tuples=250,
                summary=(
                    "The interval holds up to 59 roots of $\\zeta$, on waves that grow extremely fast to the left. "
                    "More waves are harder, until the difficulty levels off at about 59 roots."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    at_pole_axis,
                    ParamAxis("d", -20.0, 0.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("d1", -3.0, -1.0, 0.5),
                    ParamAxis("d2", -30.0, -3.0, 0.5, ParamNotation.NEG_POW2),
                ),
                n_tuples=90,
                summary=(
                    "The root lies left of the pole, up to extremely close to it, with the upper bound even closer. "
                    "The function falls to minus infinity at the pole."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    at_pole_axis,
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -30.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 0.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=100,
                summary=(
                    "The root lies right of the pole, up to extremely close to it, and the interval reaches up to "
                    "extremely far into the flat tail. Wider intervals are harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    at_pole_axis,
                    ParamAxis("d", 0.0, 9.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d1", -10.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 9.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=100,
                summary=(
                    "The root lies where the function has nearly leveled off just above 1. The further out and the "
                    "wider the interval, the harder the test problems, until the difficulty levels off."
                ),
            ),
        )

    def check_param_tuple_validity(self, x0: float, d: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`.

        The rounded bounds are compared with the root and the pole, so that a tuple with a bound that rounds
        to the root or to the pole is not valid.
        """
        conditions = RiemannZetaFunctionParamConditions
        lower, upper = self.interval_bounds(x0, d, d1, d2)
        if not (x0 == 1.0 or (x0 < 0.0 and x0 % 2.0 == 0.0)):
            return ParamTupleValidity.new_invalid(conditions.X0_IS_1_OR_NEGATIVE_EVEN_INTEGER)
        elif not lower < x0 + d < upper:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        elif x0 == 1.0:
            return self._check_param_tuple_validity_at_x0_1(d, d1, d2, lower=lower, upper=upper)
        else:
            return self._check_param_tuple_validity_at_negative_x0(x0, d, d1, d2, lower=lower, upper=upper)

    test_cases = (
        FormulaTestCase.value(params={"x0": -4.0, "d": 0.0, "d1": -1.0, "d2": 1.0}, x=-4.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"x0": -4.0, "d": 0.0, "d1": -1.0, "d2": 1.0}, x=-3.75, c=0.25, expected=0.0),
        # zeta(-3) = 1/120
        FormulaTestCase.value(
            params={"x0": -4.0, "d": 0.0, "d1": -1.0, "d2": 1.0}, x=-3.0, c=0.0, expected=1.0 / 120.0
        ),
        # x - c = 1.1 lies right of the pole
        FormulaTestCase.value(params={"x0": -2.0, "d": 0.0, "d1": -1.0, "d2": 2.9}, x=0.9, c=-0.2, expected=math.nan),
        # zeta(0) - zeta(0.5) = -1/2 + 1.4603545088095868
        FormulaTestCase.value(
            params={"x0": 1.0, "d": -0.5, "d1": -1.5, "d2": -0.25},
            x=0.0,
            c=0.0,
            expected=0.9603545088095868,
            rtol=1e-14,
        ),
        # zeta(4) - zeta(2) = pi^4/90 - pi^2/6
        FormulaTestCase.value(
            params={"x0": 1.0, "d": 1.0, "d1": 0.5, "d2": 6.0}, x=4.0, c=0.0, expected=-0.5626108331370882, rtol=1e-14
        ),
        # c = 1 halves the distance of x from the pole, so x = 7 gives u = 4
        FormulaTestCase.value(
            params={"x0": 1.0, "d": 1.0, "d1": 0.5, "d2": 6.0}, x=7.0, c=1.0, expected=-0.5626108331370882, rtol=1e-14
        ),
        # c = -0.5 shifts x, so x = 3.5 gives u = 4
        FormulaTestCase.value(
            params={"x0": 1.0, "d": 1.0, "d1": 0.5, "d2": 6.0}, x=3.5, c=-0.5, expected=-0.5626108331370882, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"x0": 1.0, "d": 1.0, "d1": 1.0, "d2": 2.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"x0": 1.0, "d": 0.0, "d1": -0.5, "d2": 0.5}),  # the pole as the root
        FormulaTestCase.invalid(params={"x0": 1.0, "d": 0.5, "d1": -0.5, "d2": 1.0}),  # the pole inside the interval
        FormulaTestCase.invalid(params={"x0": 1.0, "d": -0.5, "d1": -1.0, "d2": 0.5}),
        FormulaTestCase.invalid(params={"x0": 1.0, "d": 1.0, "d1": 2.0**-60, "d2": 2.0}),  # the lower bound rounds to 1
        # the upper bound rounds to 1
        FormulaTestCase.invalid(params={"x0": 1.0, "d": -1.0, "d1": -2.0, "d2": -(2.0**-60)}),
        # the root closer than 2^-20 to the pole, and a bound closer than 2^-30 to it
        FormulaTestCase.invalid(params={"x0": 1.0, "d": 2.0**-21, "d1": 2.0**-30, "d2": 1.0}),
        FormulaTestCase.invalid(params={"x0": 1.0, "d": -(2.0**-21), "d1": -1.0, "d2": -(2.0**-30)}),
        FormulaTestCase.invalid(params={"x0": 1.0, "d": 0.5, "d1": 2.0**-31, "d2": 1.0}),
        FormulaTestCase.invalid(params={"x0": 1.0, "d": -0.5, "d1": -1.0, "d2": -(2.0**-31)}),
        FormulaTestCase.invalid(params={"x0": 1.0, "d": -0.5, "d1": -3.5, "d2": -0.25}),  # the lower bound below -2
        FormulaTestCase.invalid(params={"x0": 1.0, "d": 1001.0, "d1": 1.0, "d2": 2048.0}),  # f is too close to 0
        FormulaTestCase.invalid(params={"x0": -3.0, "d": 0.0, "d1": -0.5, "d2": 0.5}),  # neither the pole nor a root
        FormulaTestCase.invalid(params={"x0": 2.0, "d": 0.0, "d1": -0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"x0": -4.0, "d": 0.5, "d1": -0.5, "d2": 1.0}),  # a level away from the pole
        FormulaTestCase.invalid(params={"x0": -2.0, "d": 0.0, "d1": -0.5, "d2": 3.0}),  # the pole on the upper bound
        # the next root on the lower and on the upper bound
        FormulaTestCase.invalid(params={"x0": -4.0, "d": 0.0, "d1": -2.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"x0": -4.0, "d": 0.0, "d1": -1.0, "d2": 2.0}),
        FormulaTestCase.invalid(params={"x0": -4.0, "d": 0.0, "d1": -2.5, "d2": 1.0}),  # f is positive at both bounds
        FormulaTestCase.invalid(params={"x0": -160.0, "d": 0.0, "d1": -1.0, "d2": 0.5}),  # a wave is too high
        FormulaTestCase.interval_bounds(params={"x0": 1.0, "d": 0.5, "d1": 0.25, "d2": 2.5}, expected=(1.25, 3.5)),
        FormulaTestCase.interval_bounds(params={"x0": -2.0, "d": 0.0, "d1": -5.0, "d2": 2.5}, expected=(-7.0, 0.5)),
    )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _check_param_tuple_validity_at_x0_1(
        d: float, d1: float, d2: float, *, lower: float, upper: float
    ) -> ParamTupleValidity:
        """Check the conditions that apply only at ``x0 = 1``; the root must lie inside ``[lower, upper]``."""
        conditions = RiemannZetaFunctionParamConditions
        if d < 0.0:
            is_on_1_side_of_pole = upper < 1.0
        else:
            is_on_1_side_of_pole = lower > 1.0
        if not is_on_1_side_of_pole:
            return ParamTupleValidity.new_invalid(conditions.AT_X0_1_INTERVAL_LIES_ON_1_SIDE_OF_POLE)
        elif not abs(d) >= LOWEST_DISTANCE_OF_ROOT_FROM_POLE:
            return ParamTupleValidity.new_invalid(conditions.AT_X0_1_ROOT_IS_AWAY_FROM_POLE)
        elif not min(abs(d1), abs(d2)) >= LOWEST_DISTANCE_OF_BOUND_FROM_POLE:
            return ParamTupleValidity.new_invalid(conditions.AT_X0_1_BOUNDS_ARE_AWAY_FROM_POLE)
        elif not d1 >= _LOWEST_D1_FROM_POLE:
            return ParamTupleValidity.new_invalid(conditions.AT_X0_1_INTERVAL_STARTS_RIGHT_OF_WAVES)

        # this value is 1 - zeta(1 + d)
        value_at_limit = hurwitz_zeta_difference(
            _DISTANCE_FROM_POLE_AT_LIMIT, _DISTANCE_FROM_POLE_AT_LIMIT - d, d, q=1.0
        )
        if d > 0.0 and not -value_at_limit >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.AT_X0_1_FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        else:
            return ParamTupleValidity.new_valid()

    def _check_param_tuple_validity_at_negative_x0(
        self, x0: float, d: float, d1: float, d2: float, *, lower: float, upper: float
    ) -> ParamTupleValidity:
        """Check the conditions that apply only at a negative ``x0``; the root must lie inside ``[lower, upper]``."""
        conditions = RiemannZetaFunctionParamConditions
        if d != 0.0:
            return ParamTupleValidity.new_invalid(conditions.AT_NEGATIVE_X0_D_IS_0)
        elif not upper < 1.0:
            return ParamTupleValidity.new_invalid(conditions.AT_NEGATIVE_X0_INTERVAL_ENDS_LEFT_OF_POLE)

        # A wave inside the interval can be higher than ``|f|`` at both bounds, and the search for the c-range checks
        # ``|f|`` only at the bounds.
        if not self._highest_possible_abs_value(lower) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.AT_NEGATIVE_X0_FUNCTION_VALUES_ARE_WITHIN_LIMIT)
        elif not self._has_opposite_signs_at_bounds(x0, d, d1, d2):
            return ParamTupleValidity.new_invalid(conditions.AT_NEGATIVE_X0_BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    @staticmethod
    def _highest_possible_abs_value(lower: float) -> float:
        """Return an upper bound of ``|zeta(x - c)|`` on the waves, for an interval with the lower bound `lower`.

        The result is an upper bound only where ``|zeta|`` nears `HIGHEST_ABS_FUNCTION_VALUE`. Next to
        ``x = 0``, a wave can be higher than the result, but there both the wave and the result are far below that
        limit.
        """
        # The c-range ends where f no longer has opposite signs at the bounds, so ``x - c`` stays right of the first
        # root at or left of `lower`.
        root_at_or_below_lower = 2.0 * math.floor(0.5 * lower)
        # The reflection formula gives ``|zeta(x)|`` as ``2*(2*pi)^(x - 1)*|sin(pi*x/2)|*Gamma(1 - x)*zeta(1 - x)``.
        # Where ``|zeta|`` nears the limit, ``(2*pi)^(x - 1)*Gamma(1 - x)`` grows as x decreases, and ``2*zeta(1 - x)``
        # is below 2.1.
        return 2.1 * (2.0 * math.pi) ** (root_at_or_below_lower - 1.0) * gamma_function(1.0 - root_at_or_below_lower)


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RiemannZetaFunctionPresentation(FormulaPresentation, formula=RiemannZetaFunction):
    """This class declares what a reader sees of `RiemannZetaFunction`."""

    param_presentations = (
        ParamPresentation(
            "x0",
            latex_symbol="x_0",
            meaning=(
                r"The reference point of the root and the bounds: the pole at 1, or one of the roots of $\zeta$, a "
                r"negative even integer."
            ),
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                r"The signed distance from $\param{x0}$ to the root, at $\c = 0$, which sets the level. The distance "
                r"is 0 if the root is one of the roots of $\zeta$; otherwise, its sign is the side of the pole on "
                r"which the interval lies."
            ),
        ),
        ParamPresentation(
            "d1", latex_symbol="d_1", meaning=r"The signed distance from $\param{x0}$ to the lower bound."
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning=r"The signed distance from $\param{x0}$ to the upper bound."
        ),
    )
    definitions = (
        (
            r"\tmp{u}",
            r"\begin{cases} 1 + \frac{\param{d}}{\param{d} + \c} (\x - 1) & \text{for}\: \param{x0} = 1 \:\text{and}\: "
            r"\param{d} \c > 0 \\ \x - \c & \text{otherwise} \end{cases}",
        ),
    )
    expression = (
        r"\begin{cases} \zeta(\tmp{u}) - \zeta(\param{x0} + \param{d}) & \text{if } \param{x0} = 1 \\ "
        r"\zeta(\tmp{u}) & \text{if } \param{x0} < 0 \end{cases}"
    )
    interval = r"[\param{x0} + \param{d1}, \param{x0} + \param{d2}]"
    summary = (
        "The Riemann zeta function, with or without a level. Right of its pole at 1, it falls from infinity to an "
        "extremely flat tail just above 1. Left of the pole, it falls to minus infinity. Left of 0, it has a root at "
        "every negative even integer, on waves that grow extremely fast to the left."
    )
    notes = (
        r"$\zeta$ is the Riemann zeta function, continued to the whole real line apart from its pole at 1.",
        root_moves_by_c_note(r"\param{x0} + \param{d}"),
        r"For $\param{x0} = 1$, where a shift by $\c$ would move the pole toward the interval, $\x$ is stretched about "
        r"the pole instead, so the pole comes no closer to the interval than at $\c = 0$.",
        r"For $\param{x0} < 0$, the interval can hold other roots of $\zeta$ besides $\param{x0}$, and $\c$ moves all "
        r"of them by the same distance.",
        shifted_or_stretched_offset_from_root_note(r"(\param{x0} + \param{d})"),
        r"For $\param{x0} = 1$, the formula subtracts the 2 values of $\zeta$ term by term in its Euler-Maclaurin sum. "
        r"Next to the root, it computes each of these differences in a form proportional to $\Delta$, so that $f$ "
        r"keeps full precision there, also where both values lie close to the limit 1.",
    )
    effect_of_c = OtherEffectOfC(
        sentence=(
            "Shifts the function along the x-axis. Next to the pole, the function is stretched about the pole instead "
            "when the shift would move the pole toward the interval."
        )
    )
