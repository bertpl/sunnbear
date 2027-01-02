"""This formula is the polygamma function, a derivative of the digamma function, minus its value at the root."""

import math

import numba

from sunnbear._core.problems.catalog.presentation_notes import root_moves_by_c_note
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
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.double_double import DoubleDouble, dd_add_float, dd_div, dd_mul, dd_mul_float, dd_sub, two_sum
from sunnbear._core.utils.math_functions import HIGHEST_POLYGAMMA_ORDER, dd_polygamma

from .extremum_locations_and_pole_offset import POLE_OFFSET

# `_HIGHEST_M` limits the number of steps of the recurrence in `dd_polygamma`: each further pole adds 1 step.
_HIGHEST_M = 1024
# `_argument_moved_off_poles` keeps this distance from the poles. At this distance, the function of the highest order is
# about 7!*2^480, which is 1.6*10^148 and so just below `HIGHEST_ABS_FUNCTION_VALUE`.
_LOWEST_DISTANCE_FROM_POLE = 2.0**-60
# `_ZETA_3` is the value of the Riemann zeta function at 3, which gives psi'' in closed form in the test cases.
_ZETA_3 = 1.2020569031595942


class PolygammaFunctionParamConditions(ParamConditionsEnum):
    """`PolygammaFunctionParamConditions` holds the conditions on the parameters of `PolygammaFunction`."""

    N_IS_INTEGER_IN_RANGE = (
        r"$\param{n}$ is an integer from 1 to 7: up to this order, $|f| \le 10^{150}$ holds at every float next to a "
        "pole"
    )
    M_IS_INTEGER_IN_RANGE = (
        r"$\param{m}$ is an integer from 0 to 1024, because each further pole makes $f$ slower to evaluate"
    )
    D_IS_IN_RANGE = (
        r"$\param{d} > 0$, and $\param{d} < 1$ if $\param{m} > 0$, so that no pole lies between $-\param{m}$ and the "
        r"lower bound"
    )
    ROOT_IS_INSIDE_INTERVAL = (
        r"$-\param{m} + \param{d} < \param{r} < \param{b}$, so that the root lies inside the interval"
    )
    ROOT_LIES_RIGHT_OF_0_OR_BETWEEN_MINUS_1_AND_0_IN_INTERVAL_ENDING_LEFT_OF_0 = (
        r"$\param{r} > 0$, or $-1 < \param{r} < 0$ and $\param{b} < 0$"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at both bounds, for $\c = 0$"


class PolygammaFunction(Formula):
    """`PolygammaFunction` is ``F(u) - F(r)`` on ``[-m + d, b]``, with ``F`` the nth derivative of the digamma function.

    ``u`` is x, stretched about a pole next to the interval. ``F`` has a pole at 0 and at each negative integer, and
    goes to 0 for a large argument:

    - for an odd ``n``, ``F`` is positive, and goes to infinity on both sides of each pole. Between 2 neighboring poles,
      it falls to a minimum and rises again. Right of 0, it falls;
    - for an even ``n``, ``F`` changes sign at each pole. Between 2 neighboring poles, it rises from minus infinity to
      infinity. Right of 0, it rises from minus infinity, and stays negative.

    The parameters are:

    - ``n`` is the order of the derivative, from 1 to `HIGHEST_POLYGAMMA_ORDER`.
    - ``m`` picks the pole left of the interval, at ``-m``. If ``b`` is positive, ``m`` is also the number of poles in
      the interval.
    - ``r`` is a root at ``c = 0``. It lies right of 0, or between the poles at -1 and 0.
    - ``d`` is the distance from the lower bound to the pole left of it.
    - ``b`` is the upper bound. If ``r`` lies between the poles at -1 and 0, so does ``b``.

    A tuple is valid only when the function has opposite signs at both bounds.

    ``c`` moves the root at ``r`` to ``x = r + c``. The stretch is about the pole at ``-m``, or about the pole at 0 if
    ``c`` and ``r`` are both negative.

    That pole stays in place, so no pole enters the interval. A shift of x would have 2 drawbacks:

    - with a lower bound extremely close to a pole, almost no range of ``c`` would keep that pole outside the interval;
    - for an odd ``n``, a pole could enter the interval unnoticed: it adds roots, but does not change the signs at the
      bounds.

    The formula moves every pole right by `POLE_OFFSET`, so that the function is finite at every x: it computes ``F(u)``
    as ``psi^(n)(u - POLE_OFFSET)``, with ``psi`` the digamma function.

    Next to a pole, `_argument_moved_off_poles` keeps ``abs(f)`` at or below `HIGHEST_ABS_FUNCTION_VALUE`.

    The 2 values of ``F`` are subtracted as double-doubles, because they nearly cancel next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §5.15. https://dlmf.nist.gov/5.15
    """

    number = (2, 7, 2, 8)
    name = "Polygamma function"
    stable_id = "wgh3xna3"
    param_names = ("n", "m", "r", "d", "b")
    param_conditions = (PolygammaFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, m: float, r: float, d: float, b: float) -> float:
        """Evaluate ``F(u) - F(r)``; NaN where ``c`` moves a positive root to the pole at ``-m`` or left of it."""
        u = _stretched_x(x, c, m, r)
        order = int(n)
        value_at_u = dd_polygamma(order, _argument_moved_off_poles(dd_sub(u, POLE_OFFSET)))
        value_at_r = dd_polygamma(order, dd_sub(DoubleDouble(r, 0.0), POLE_OFFSET))
        return dd_sub(value_at_u, value_at_r).hi

    def interval_bounds(self, n: float, m: float, r: float, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[-m + d, b]``."""
        return (-m + d, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 6 recipes: 2 right of all poles, 3 across poles, and 1 between 2 poles.

        - Right of 0, next to the pole: ``r`` from 2^-20 to 1/2, with ``b`` from 1 to 2^40.
        - Right of 0, on the tail: ``r`` from 1 to 2^20, with ``b`` from 2^21 to 2^40. ``r`` stops at 2^20, because a
          root further out is easier to find.
        - Across poles, for an even ``n``: ``m`` at the powers of 2 from 1 to 2^10, with ``r`` from 1/8 to 2^10.
        - Across poles, for an odd ``n``, with the level ``F(r)`` above the minima between the poles: ``r`` from 2^-5
          to 1/4.
        - Across poles, for an odd ``n``, with the level below those minima: ``r`` from 1 to 2^10.
        - Between 2 poles, for an even ``n``: ``m = 1``, with ``r`` from -1 to 0. Both ends of ``r`` are poles, so they
          are invalid. The recipe is small, because its test problems are far easier than those of the other recipes.

        The recipes across poles share the same values of ``m``, and have ``b`` up to 2^40.

        ``d`` starts at 2^-30, or at 2^-20 between 2 poles, and ends between 1/16 and 1/2. At its lowest values, the
        lower bound lies extremely close to the pole left of it. In the other invalid tuples, the root lies outside the
        interval, or the function has the same sign at both bounds.
        """
        m_up_to_2_pow_10_axis = ParamAxis("m", 0.0, 10.0, 1.0, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 7.0, 1.0),
                    ParamAxis("m", 0.0, 0.0, 1.0),
                    ParamAxis("r", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -30.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The root lies right of 0, close to the pole there. The wider the interval, the harder the test "
                    "problems tend to be."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 7.0, 1.0),
                    ParamAxis("m", 0.0, 0.0, 1.0),
                    ParamAxis("r", 0.0, 20.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -30.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 21.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The root lies right of 0, up to far out on the tail, and the interval is extremely wide. A root "
                    "still further out is easier to find."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 2.0, 6.0, 2.0),
                    m_up_to_2_pow_10_axis,
                    ParamAxis("r", -3.0, 10.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -30.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 2.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The order is even, and the interval holds from 1 to many poles, at each of which the function "
                    "changes sign. Wider intervals are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 7.0, 2.0),
                    m_up_to_2_pow_10_axis,
                    ParamAxis("r", -5.0, -2.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d", -30.0, -4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The order is odd, and the level lies above the minima of the function between its poles, so the "
                    "interval holds from 3 to many roots. Wider intervals are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 7.0, 2.0),
                    m_up_to_2_pow_10_axis,
                    ParamAxis("r", 0.0, 10.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -30.0, -4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 2.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The order is odd, and the level lies below the minima of the function between its poles, so the "
                    "only root lies right of the poles. Wider intervals are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 2.0, 6.0, 2.0),
                    ParamAxis("m", 1.0, 1.0, 1.0),
                    ParamAxis("r", -1.0, 0.0, 0.05),
                    ParamAxis("d", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", -15.0, -2.0, 0.5, ParamNotation.NEG_POW2),
                ),
                n_tuples=80,
                summary=(
                    "The order is even, and the interval lies between 2 neighboring poles, so the function rises from "
                    "far below 0 to far above it."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, m: float, r: float, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = PolygammaFunctionParamConditions
        if not (1.0 <= n <= HIGHEST_POLYGAMMA_ORDER and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        elif not (0.0 <= m <= _HIGHEST_M and m == math.floor(m)):
            return ParamTupleValidity.new_invalid(conditions.M_IS_INTEGER_IN_RANGE)
        elif not (d > 0.0 and (m == 0.0 or d < 1.0)):
            return ParamTupleValidity.new_invalid(conditions.D_IS_IN_RANGE)
        elif not -m + d < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        elif not (r > 0.0 or (-1.0 < r < 0.0 and b < 0.0)):
            return ParamTupleValidity.new_invalid(
                conditions.ROOT_LIES_RIGHT_OF_0_OR_BETWEEN_MINUS_1_AND_0_IN_INTERVAL_ENDING_LEFT_OF_0
            )
        elif not self._has_opposite_signs_at_bounds(n, m, r, d, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # psi'(1) = pi^2/6 and psi'(1/2) = pi^2/2
        FormulaTestCase.value(
            params={"n": 1.0, "m": 0.0, "r": 1.0, "d": 0.25, "b": 8.0},
            x=0.5,
            c=0.0,
            expected=math.pi**2 / 3.0,
            rtol=1e-15,
        ),
        # psi''(1) = -2*zeta(3) and psi''(1/2) = -14*zeta(3)
        FormulaTestCase.value(
            params={"n": 2.0, "m": 0.0, "r": 1.0, "d": 0.25, "b": 8.0},
            x=0.5,
            c=0.0,
            expected=-12.0 * _ZETA_3,
            rtol=1e-15,
        ),
        FormulaTestCase.value(params={"n": 1.0, "m": 0.0, "r": 1.0, "d": 0.25, "b": 8.0}, x=1.0, c=0.0, expected=0.0),
        # c = 2 stretches x about the pole at -1 by the factor 1/2, so x = 5 is u = 2, and psi'(2) = psi'(1) - 1
        FormulaTestCase.value(
            params={"n": 1.0, "m": 1.0, "r": 1.0, "d": 0.25, "b": 8.0}, x=5.0, c=2.0, expected=-1.0, rtol=1e-15
        ),
        # c = -1 stretches x about the pole at -1 by the factor 2, so x = 1/2 is u = 2, and psi''(2) = psi''(1) + 2
        FormulaTestCase.value(
            params={"n": 2.0, "m": 1.0, "r": 1.0, "d": 0.25, "b": 8.0}, x=0.5, c=-1.0, expected=2.0, rtol=1e-15
        ),
        # with the root at -1/2, c = 1/4 stretches x about the pole at -1 by the factor 2/3, so x = -5/8 is u = -3/4;
        # psi''(-1/2) = 16 - 14*zeta(3), and psi''(-3/4) = 128/27 - 2*pi^3 - 56*zeta(3)
        FormulaTestCase.value(
            params={"n": 2.0, "m": 1.0, "r": -0.5, "d": 0.25, "b": -0.125},
            x=-0.625,
            c=0.25,
            expected=128.0 / 27.0 - 16.0 - 2.0 * math.pi**3 - 42.0 * _ZETA_3,
            rtol=1e-14,
        ),
        # c = -1/4 stretches x about the pole at 0 by the factor 2/3, so x = -3/8 is u = -1/4, and
        # psi''(-1/4) = 128 + 2*pi^3 - 56*zeta(3)
        FormulaTestCase.value(
            params={"n": 2.0, "m": 1.0, "r": -0.5, "d": 0.25, "b": -0.125},
            x=-0.375,
            c=-0.25,
            expected=112.0 + 2.0 * math.pi**3 - 42.0 * _ZETA_3,
            rtol=1e-14,
        ),
        # c moves the root to the pole at -1
        FormulaTestCase.value(
            params={"n": 1.0, "m": 1.0, "r": 1.0, "d": 0.25, "b": 8.0}, x=0.5, c=-2.0, expected=math.nan
        ),
        # the poles at -1 and 0 lie right of x, at a distance of 2^-60 + 2^-120
        FormulaTestCase.value(
            params={"n": 1.0, "m": 2.0, "r": 1.0, "d": 0.25, "b": 8.0}, x=-1.0, c=0.0, expected=2.0**120, rtol=1e-15
        ),
        FormulaTestCase.value(
            params={"n": 2.0, "m": 2.0, "r": 1.0, "d": 0.25, "b": 8.0}, x=0.0, c=0.0, expected=2.0**181, rtol=1e-15
        ),
        # at x = 2^-60, the pole at 2^-60 + 2^-120 lies 2^-120 right of x, and the formula evaluates F 2^-60 left of it
        FormulaTestCase.value(
            params={"n": 7.0, "m": 1.0, "r": 1.0, "d": 0.25, "b": 8.0},
            x=2.0**-60,
            c=0.0,
            expected=math.factorial(7) * 2.0**480,
            rtol=1e-15,
        ),
        # c stretches x to a u at a distance of about 2^-150 from the pole at 2^-60 + 2^-120, so u is closer to the pole
        # than any float64 is; the formula evaluates F at a distance of 2^-60 from the pole
        FormulaTestCase.value(
            params={"n": 7.0, "m": 0.0, "r": 1.0, "d": 0.25, "b": 8.0},
            x=2.0**-60 + 2.0**-90,
            c=2.0**-30 - 2.0**-60,
            expected=math.factorial(7) * 2.0**480,
            rtol=1e-15,
        ),
        FormulaTestCase.invalid(params={"n": 0.0, "m": 0.0, "r": 1.0, "d": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 8.0, "m": 0.0, "r": 1.0, "d": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "m": 0.0, "r": 1.0, "d": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "m": -1.0, "r": 2.0, "d": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1025.0, "r": 1.0, "d": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 0.5, "r": 1.0, "d": 0.25, "b": 8.0}),
        # the lower bound on the pole at -1, and past the pole at 0
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1.0, "r": 1.0, "d": 0.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1.0, "r": 1.0, "d": 1.25, "b": 8.0}),
        # the root on the lower bound, and on the upper bound
        FormulaTestCase.invalid(params={"n": 1.0, "m": 0.0, "r": 0.25, "d": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 0.0, "r": 8.0, "d": 0.25, "b": 8.0}),
        # the root on the pole at -1, and on the pole at 0
        FormulaTestCase.invalid(params={"n": 2.0, "m": 1.0, "r": -1.0, "d": 0.25, "b": -0.25}),
        FormulaTestCase.invalid(params={"n": 2.0, "m": 1.0, "r": 0.0, "d": 0.25, "b": -0.25}),
        # the root between the poles at -2 and -1
        FormulaTestCase.invalid(params={"n": 2.0, "m": 2.0, "r": -1.5, "d": 0.25, "b": -1.25}),
        # the root between the poles at -1 and 0, and the upper bound right of the pole at 0
        FormulaTestCase.invalid(params={"n": 2.0, "m": 1.0, "r": -0.5, "d": 0.25, "b": 1.0}),
        # f has 2 roots between the poles at -1 and 0, and is positive at both bounds
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1.0, "r": -0.25, "d": 0.125, "b": -0.125}),
        FormulaTestCase.interval_bounds(
            params={"n": 1.0, "m": 3.0, "r": 1.0, "d": 0.25, "b": 8.0}, expected=(-2.75, 8.0)
        ),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# These functions stand outside the formula's class, because numba compiles no methods.
@numba.njit
def _stretched_x(x: float, c: float, m: float, r: float) -> DoubleDouble:
    """Return ``u``, which is x stretched about a pole such that ``x = r + c`` gives ``u = r``.

    The stretch is about the pole at 0 if ``c`` and ``r`` are both negative. Otherwise, it is about the pole at ``-m``,
    and the result is NaN if ``r + c`` lies on that pole or left of it.
    """
    if c < 0.0 and r < 0.0:
        stretch_factor = dd_div(DoubleDouble(r, 0.0), two_sum(r, c))
        return dd_mul_float(stretch_factor, x)
    elif r + m + c > 0.0:
        # the distances to the pole at -m are double-doubles, because x, r and c can be far smaller than m
        distance_of_r = two_sum(r, m)
        stretch_factor = dd_div(distance_of_r, dd_add_float(distance_of_r, c))
        return dd_add_float(dd_mul(two_sum(x, m), stretch_factor), -m)
    else:
        return DoubleDouble(math.nan, math.nan)


@numba.njit
def _argument_moved_off_poles(v: DoubleDouble) -> DoubleDouble:
    """Return ``v``, or if it lies closer than 2^-60 to a pole of ``psi^(n)``, the point at that distance from the pole.

    That point lies on the same side of the pole as ``v``, so that the function keeps its sign there.
    """
    # the poles are 0 and the negative integers; a NaN takes the `else` branch, and stays NaN
    if v.hi < 0.5:
        nearest_pole = float(math.floor(v.hi + 0.5))
    else:
        nearest_pole = 0.0
    distance = dd_add_float(v, -nearest_pole).hi
    if abs(distance) < _LOWEST_DISTANCE_FROM_POLE:
        return two_sum(nearest_pole, math.copysign(_LOWEST_DISTANCE_FROM_POLE, distance))
    else:
        return v


# ==================================================================================================
#  Presentation
# ==================================================================================================
class PolygammaFunctionPresentation(FormulaPresentation, formula=PolygammaFunction):
    """This class declares what a reader sees of `PolygammaFunction`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                "The order of the derivative. For an odd order, the function goes to infinity on both sides of each "
                "pole. For an even order, it changes sign there."
            ),
        ),
        ParamPresentation(
            "m",
            latex_symbol="m",
            meaning=(
                r"Picks the pole left of the interval, at $-\param{m}$. If $\param{b} > 0$, $\param{m}$ is also the "
                "number of poles in the interval."
            ),
        ),
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of a root at $\c = 0$, which sets the level. It lies right of 0, or between the poles "
                "at $-1$ and 0."
            ),
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The distance from the lower bound to the pole left of it."),
        ParamPresentation(
            "b",
            latex_symbol="b",
            meaning="The upper bound of the interval. A negative one lies between the poles at $-1$ and 0.",
        ),
    )
    definitions = (
        (r"\tmp{\delta}", r"2^{-60} + 2^{-120}"),
        (r"\fn{F}(\x)", r"\psi^{(\param{n})}(\x - \tmp{\delta})"),
        (
            r"\tmp{u}",
            r"\begin{cases} \frac{\param{r}}{\param{r} + \c} \x & \text{for}\: \c < 0 \text{ and } \param{r} < 0 \\ "
            r"\frac{\param{r} + \param{m}}{\param{r} + \param{m} + \c} (\x + \param{m}) - \param{m} & "
            r"\text{otherwise} \end{cases}",
        ),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = r"[-\param{m} + \param{d}, \param{b}]"
    summary = (
        "A derivative of the digamma function, with poles at 0 and at the negative integers, minus a level. For an "
        "odd order, it has a minimum between 2 neighboring poles. For an even order, it rises there from minus "
        "infinity to infinity. Right of 0, it levels off to an extremely flat tail."
    )
    notes = (
        r"$\psi^{(\param{n})}$ is the derivative of order $\param{n}$ of the digamma function "
        r"$\psi(\x) = \frac{\Gamma'(\x)}{\Gamma(\x)}$. The 1st derivative is known as the trigamma function. For an "
        r"even order, $f$ also changes sign at every pole, where it has no root.",
        root_moves_by_c_note(r"\param{r}"),
        r"$\c$ stretches $\x$ about a pole next to the interval. That pole stays in place, and no pole enters the "
        r"interval. If $\c$ shifted $\x$, a lower bound extremely close to a pole would leave almost no range of "
        r"$\c$.",
        r"A shift of $\x$ could also let a pole enter the interval unnoticed for an odd order: $f$ goes to infinity "
        r"on both sides of a pole, so the pole would add roots without changing the signs at the bounds.",
        r"$\tmp{\delta}$ moves the poles of $f$, so that no float lies on a pole and $f$ is finite at every $\x$. "
        r"$\tmp{\delta}$ has 2 terms, because $2^{-60}$ alone would move the pole at 0 to a float.",
        r"Where the argument of $\psi^{(\param{n})}$ lies closer than $2^{-60}$ to a pole, the formula evaluates the "
        r"function at that distance from the pole, on the same side, so that $|f| \le 10^{150}$.",
        r"The 2 values of $\fn{F}$ nearly cancel next to the root. They are computed and subtracted with about 80 "
        r"correct bits, so that $f$ stays accurate there.",
    )
    effect_of_c = OtherEffectOfC(sentence="Stretches the function along the x-axis about a pole next to the interval.")
