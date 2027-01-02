"""This formula is the sawtooth wave's Fourier partial sum minus a level: steep climbs joined by falling lines."""

import math

import numba

from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason, every_root_moves_by_c_note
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
from sunnbear._core.utils.math_functions import argument_minus_sine, offset_from_root


class SawtoothWaveFourierPartialSumParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `SawtoothWaveFourierPartialSum`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    M_IS_NON_NEGATIVE_INTEGER = r"$\param{m}$ is an integer of at least 0"
    D2_IS_BETWEEN_0_AND_1 = (
        r"$0 < \param{d2} < 1$, because $\fn{S}$ is 0 at both bounds for $\param{d2} = 0$ and $\param{d2} = 1$, and a "
        r"larger $\param{d2}$ gives the interval of a smaller $\param{m}$, moved by whole periods"
    )
    BOUNDS_ARE_AWAY_FROM_MIDDLE_OF_FALLING_LINES = (
        r"$\param{d2} \ge 2^{-20}$, so that the bounds lie away from the points halfway between 2 climbs, where "
        rf"$\fn{{S}}$ is 0, {c_range_too_narrow_reason()}"
    )
    AT_M_0_LOWER_BOUND_LIES_BELOW_UPPER_BOUND = (
        r"for $\param{m} = 0$, $\param{d2} < \frac{1}{2}$, so that the lower bound lies below the upper bound"
    )
    D_IS_NOT_NEGATIVE_AND_BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$0 \le \param{d} < \fn{S}\left(\left|\frac{1}{2} - \param{d2}\right|\right)$, so that $f$ has opposite signs "
        r"at both bounds for $\c = 0$; a negative level would give the same curves, turned by 180 degrees"
    )


class SawtoothWaveFourierPartialSum(Formula):
    """`SawtoothWaveFourierPartialSum` is ``S(x - c) - d`` on ``[-1/2 + d2, m + 1/2 - d2]``.

    ``S(y) = (2/pi)*sum(k = 1 … n) sin(2*pi*k*y)/k`` is the Fourier series of a sawtooth wave cut off after ``n`` terms.
    The wave has period 1: it falls from 1 to -1 along the line ``1 - 2*y`` on ``(0, 1)``, and jumps back up at each
    integer.

    ``S`` has a climb in place of each jump. The center of the climb lies at the integer, where the slope of ``S`` is
    ``4*n``.

    With many terms, ``S`` overshoots the wave by about 9 % of the jump on both sides of a climb, and has ripples along
    the falling lines (the Gibbs phenomenon).

    - ``n`` is the number of terms, an integer of at least 1. Each evaluation computes that many sines.
    - ``m`` is the number of climbs after the one at 0, an integer of at least 0.
    - ``d`` is the level, at least 0. ``S`` is odd, so a negative level would give the same curves, turned by 180
      degrees.
    - ``d2`` is the distance from -1/2 to the lower bound, and from the upper bound to ``m + 1/2``. It is at least
      2^-20 and below 1, and below 1/2 for ``m = 0``.

      If ``d2`` is above 1/2, the interval starts after the climb at 0 and ends before the one at ``m``.

    At ``d = 0``, the roots are the multiples of 1/2: the center of each climb, and the half-integer on each falling
    line.

    At a half-integer, the slope of ``S`` is -4 for an odd ``n``. For an even ``n``, the first 2 derivatives of ``S``
    are 0 there, so the root is a triple root.

    A level above 0 crosses each climb and each falling line of the interval at least once, and can cross a falling line
    with ripples several times.

    A tuple is valid only when the function has opposite signs at both bounds. ``S`` is odd and has period 1, so the
    signs are opposite exactly when ``d < S(abs(1/2 - d2))``.

    ``c`` shifts x, so every root moves by ``c``.
    """

    number = (2, 12, 8)
    name = "Fourier partial sum of the sawtooth wave"
    stable_id = "xs2u7366"
    param_names = ("n", "m", "d", "d2")
    param_conditions = (SawtoothWaveFourierPartialSumParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, m: float, d: float, d2: float) -> float:
        """Evaluate ``S(x - c) - d``."""
        return _fourier_partial_sum(x, c, int(n)) - d

    def interval_bounds(self, n: float, m: float, d: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-1/2 + d2, m + 1/2 - d2]``."""
        return (-0.5 + d2, m + 0.5 - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 2 with 1 climb, 1 with many climbs, and 2 with 1 falling line.

        - 1 climb with the root at its center: ``m = 0`` and ``d = 0``, with ``n`` from 1 to 2^12 and ``d2`` from 2^-20
          to 1/4.
        - 1 climb with a root above its center: ``m = 0``, with ``n`` from 1 to 2^12, ``d`` from 0.05 to 1 and ``d2``
          from 0 to 0.5. The recipe with the root at the center covers the levels near 0.
        - Many climbs: ``n`` from 1 to 2^12, ``m`` from 1 to 2^30, ``d`` from 0 to 1 and ``d2`` from 0 to 0.5.
        - 1 falling line, at an odd ``n``: ``m = 1``, with ``n`` from 3 to 2^12 + 1, ``d`` from 0 to 1 and ``d2`` from
          0.5 to 1.
        - 1 falling line, at an even ``n``: ``m = 1`` and ``d = 0``, so that the root is a triple root, with ``n`` from
          2 to 2^12 and ``d2`` from 0.5 to 1.

        `check_param_tuple_validity` drops the tuples whose level is too high for their ``d2``, and those with a bound
        at the center of a climb or halfway between 2 climbs.

        ``n`` stops at about 2^12 in every recipe, because each evaluation computes ``n`` sines.
        """
        n_axis = ParamAxis("n", 0.0, 12.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER)
        no_further_climb_axis = ParamAxis("m", 0.0, 0.0, 1.0)
        one_further_climb_axis = ParamAxis("m", 1.0, 1.0, 1.0)
        zero_level_axis = ParamAxis("d", 0.0, 0.0, 1.0)
        return (
            ParamProductGrid(
                axes=(
                    n_axis,
                    no_further_climb_axis,
                    zero_level_axis,
                    ParamAxis("d2", -20.0, -2.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The root lies at the center of 1 climb, and the bounds lie up to extremely close to where the "
                    "function crosses 0 again. Steeper climbs are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    n_axis,
                    no_further_climb_axis,
                    ParamAxis("d", 0.05, 1.0, 0.05),
                    ParamAxis("d2", 0.0, 0.5, 0.01),
                ),
                n_tuples=230,
                summary="The interval holds 1 climb, with a root above its center. Steeper climbs are harder.",
            ),
            ParamProductGrid(
                axes=(
                    n_axis,
                    ParamAxis("m", 0.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", 0.0, 1.0, 0.05),
                    ParamAxis("d2", 0.0, 0.5, 0.05),
                ),
                n_tuples=300,
                summary=(
                    "The interval holds from 2 to about 1 billion climbs, with a root on each climb and on each "
                    "falling line between them. More climbs are harder, until the difficulty levels off."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 12.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    one_further_climb_axis,
                    ParamAxis("d", 0.0, 1.0, 0.05),
                    ParamAxis("d2", 0.5, 1.0, 0.01),
                ),
                n_tuples=110,
                summary=(
                    "The interval lies between 2 climbs, where the function falls along a slanted line with ripples. "
                    "These test problems are easy."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 12.0, 1.0, ParamNotation.POW2),
                    one_further_climb_axis,
                    zero_level_axis,
                    ParamAxis("d2", 0.5, 1.0, 0.01),
                ),
                n_tuples=60,
                summary=(
                    "The interval lies between 2 climbs, and the root lies halfway, where the function is flat because "
                    "the number of terms is even."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, m: float, d: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SawtoothWaveFourierPartialSumParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)
        elif not (m >= 0.0 and m == math.floor(m)):
            return ParamTupleValidity.new_invalid(conditions.M_IS_NON_NEGATIVE_INTEGER)
        elif not 0.0 < d2 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D2_IS_BETWEEN_0_AND_1)
        elif not d2 >= 2.0**-20:
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_ARE_AWAY_FROM_MIDDLE_OF_FALLING_LINES)
        elif m == 0.0 and d2 >= 0.5:
            return ParamTupleValidity.new_invalid(conditions.AT_M_0_LOWER_BOUND_LIES_BELOW_UPPER_BOUND)
        elif not (d >= 0.0 and self._has_opposite_signs_at_bounds(n, m, d, d2)):
            return ParamTupleValidity.new_invalid(conditions.D_IS_NOT_NEGATIVE_AND_BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at n = 2, S(1/8) = (2/pi)*(sin(pi/4) + sin(pi/2)/2)
        FormulaTestCase.value(
            params={"n": 2.0, "m": 1.0, "d": 0.25, "d2": 0.25},
            x=0.125,
            c=0.0,
            expected=(2.0 / math.pi) * (math.sqrt(0.5) + 0.5) - 0.25,
        ),
        # at n = 4, S(3/8) = (2/pi)*(sin(3*pi/4) + sin(3*pi/2)/2 + sin(9*pi/4)/3 + sin(3*pi)/4)
        FormulaTestCase.value(
            params={"n": 4.0, "m": 1.0, "d": 0.25, "d2": 0.25},
            x=0.375,
            c=0.0,
            expected=(2.0 / math.pi) * (math.sqrt(0.5) * 4.0 / 3.0 - 0.5) - 0.25,
        ),
        FormulaTestCase.value(
            params={"n": 1.0, "m": 1.0, "d": 0.0, "d2": 0.25}, x=0.25, c=0.0, expected=2.0 / math.pi
        ),  # the maximum of a sine
        # next to the triple root of an even n: at n = 2, S(1/2 + v) = -(4/pi)*sin(2*pi*v)*sin(pi*v)^2
        FormulaTestCase.value(
            params={"n": 2.0, "m": 1.0, "d": 0.0, "d2": 0.25},
            x=0.5 + 2.0**-20,
            c=0.0,
            expected=-(4.0 / math.pi) * math.sin(math.pi * 2.0**-19) * math.sin(math.pi * 2.0**-20) ** 2,
            rtol=1e-14,
            atol=0.0,
        ),
        FormulaTestCase.value(params={"n": 3.0, "m": 1.0, "d": 0.0, "d2": 0.25}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"n": 3.0, "m": 1.0, "d": 0.0, "d2": 0.25}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"n": 3.0, "m": 1.0, "d": 0.0, "d2": 0.25}, x=1.25, c=0.25, expected=0.0
        ),  # c moves the root at 1
        FormulaTestCase.invalid(params={"n": 0.0, "m": 1.0, "d": 0.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n": 1.5, "m": 1.0, "d": 0.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": -1.0, "d": 0.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": 0.5, "d": 0.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": 1.0, "d": -0.25, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": 1.0, "d": 0.0, "d2": 0.0}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": 1.0, "d": 0.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": 1.0, "d": 0.0, "d2": 2.0**-21}),  # the bounds too close to roots
        FormulaTestCase.invalid(params={"n": 3.0, "m": 0.0, "d": 0.0, "d2": 0.75}),  # the bounds in the wrong order
        FormulaTestCase.invalid(params={"n": 1.0, "m": 0.0, "d": 0.5, "d2": 0.45}),  # S(0.05) is about 0.2
        FormulaTestCase.interval_bounds(params={"n": 2.0, "m": 1.0, "d": 0.25, "d2": 0.125}, expected=(-0.375, 1.375)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SawtoothWaveFourierPartialSumPresentation(FormulaPresentation, formula=SawtoothWaveFourierPartialSum):
    """This class declares what a reader sees of `SawtoothWaveFourierPartialSum`."""

    param_presentations = (
        ParamPresentation(
            "n", latex_symbol="n", meaning="The number of terms. The larger it is, the steeper the climbs."
        ),
        ParamPresentation(
            "m",
            latex_symbol="m",
            meaning=(
                r"The number of climbs after the one at 0, so the climbs lie at $0, 1, \ldots, \param{m}$ for "
                r"$\c = 0$."
            ),
        ),
        ParamPresentation(
            "d", latex_symbol="d", meaning="The level. The sawtooth wave itself falls from 1 to $-1$ between 2 climbs."
        ),
        ParamPresentation(
            "d2",
            latex_symbol="d_2",
            meaning=(
                r"The distance from $-\frac{1}{2}$ to the lower bound, and from the upper bound to $\param{m} + "
                r"\frac{1}{2}$. If $\param{d2}$ is above $\frac{1}{2}$, the interval starts after the climb at 0 and "
                r"ends before the one at $\param{m}$."
            ),
        ),
    )
    definitions = ((r"\fn{S}(\x)", r"\frac{2}{\pi} \sum_{k=1}^{\param{n}} \frac{\sin(2 \pi k \x)}{k}"),)
    expression = r"\fn{S}(\x - \c) - \param{d}"
    interval = r"\left[-\frac{1}{2} + \param{d2}, \param{m} + \frac{1}{2} - \param{d2}\right]"
    summary = (
        "A Fourier partial sum of the sawtooth wave, minus a level. With many terms, the function falls along slanted "
        "lines with ripples, and climbs steeply between them. The level crosses every climb and every falling line in "
        "the interval."
    )
    notes = (
        r"The sawtooth wave falls from 1 to $-1$ along the line $1 - 2 \x$ between 0 and 1, jumps back up at 1, and "
        r"repeats with period 1. The factors $\frac{2}{\pi}$ and $2 \pi$ give the wave its height of 1 and its "
        r"period of 1.",
        r"$\fn{S}$ has a climb in place of each jump, with slope $4 \param{n}$ at its center.",
        r"With many terms, $\fn{S}$ overshoots the wave by about 9 % of the jump on both sides of a climb, and has "
        r"ripples along the falling lines. The overshoot and the ripples are called the Gibbs phenomenon.",
        r"At $\param{d} = 0$, the function has a root at the center of each climb, and another root halfway between "
        r"each climb and the next.",
        r"At $\param{d} = 0$, the slope halfway between 2 climbs is $-4$ for an odd $\param{n}$. For an even "
        r"$\param{n}$, the first 2 derivatives are 0 there, so that the root is a triple root, where the function is "
        r"flat.",
        r"The formula computes the sines from the distance of $\x - \c$ to the nearest multiple of $\frac{1}{2}$, so "
        r"that the sines keep full precision next to the roots at $\param{d} = 0$.",
        r"Next to a triple root, the formula also leaves out the linear part of each sine. These parts add up to 0 "
        r"there, but their rounding errors would be larger than the function itself.",
        r"The recipes stop at about $2^{12}$ terms, because each evaluation computes 1 sine per term.",
        every_root_moves_by_c_note(),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)


# ==================================================================================================
#  Helpers
# ==================================================================================================
# These functions stand outside the formula's class, because numba compiles no methods.
@numba.njit
def _fourier_partial_sum(x: float, c: float, n: int) -> float:
    """Return ``S(x - c)``, the sum of the sawtooth wave's first ``n`` Fourier terms.

    ``S`` is 0 at every multiple of 1/2. The function computes the sines from the offset of ``x - c`` from the nearest
    of these zeros, so that the sines keep full precision next to that zero.
    """
    nearest_zero = 0.5 * math.floor(2.0 * (x - c) + 0.5)
    angle = 2.0 * math.pi * offset_from_root(x, c, nearest_zero)
    if nearest_zero == math.floor(nearest_zero):
        # Next to an integer, all sines have the same sign, so the sum does not cancel. Further from the integer, the
        # sum is about as large as its first term, so it loses little precision.
        total = _sum_of_sines(angle, n, sign_ratio=1.0)
    elif abs(n * angle) > 3.0:
        # At the offset v from a half-integer, the k-th sine is (-1)^k*sin(2*pi*k*v). This far from the half-integer,
        # the sum is about as large as its first term, so it loses little precision.
        total = _sum_of_sines(angle, n, sign_ratio=-1.0)
    else:
        total = _sum_of_alternating_sines_at_small_angle(angle, n)
    return 2.0 / math.pi * total


@numba.njit
def _sum_of_sines(angle: float, n: int, sign_ratio: float) -> float:
    """Return ``sum(k = 1 … n) sign_ratio^k*sin(k*angle)/k``, where ``sign_ratio`` is 1 or -1."""
    total = 0.0
    sign = 1.0
    for k in range(1, n + 1):
        sign *= sign_ratio
        total += sign * math.sin(k * angle) / k
    return total


@numba.njit
def _sum_of_alternating_sines_at_small_angle(angle: float, n: int) -> float:
    """Return ``sum(k = 1 … n) (-1)^k*sin(k*angle)/k`` without cancellation next to ``angle = 0``.

    The linear part of the k-th term is ``(-1)^k*angle``. For an even ``n``, these parts add up to 0, and next to
    ``angle = 0``, their rounding errors would be far larger than the sum, which is of the order of ``angle^3``.

    The function therefore sums the terms without their linear parts, and adds the sum of those parts.
    """
    total = 0.0
    sign = 1.0
    for k in range(1, n + 1):
        sign = -sign
        total -= sign * argument_minus_sine(k * angle) / k
    if n % 2 == 1:
        # the linear parts of an odd number of terms add up to -angle
        total -= angle
    return total
