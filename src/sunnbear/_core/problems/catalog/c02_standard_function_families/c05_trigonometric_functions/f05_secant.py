"""This formula is the secant minus a level, ``sec(u) - (1 + d)``, on an interval that can hold many of its poles."""

import math

import numba

from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason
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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.double_double import DD_PI, DoubleDouble, cosine_and_sine_of_double_double, two_sum
from sunnbear._core.utils.math_functions import can_subtract_without_cancellation, offset_from_root

# `_DD_HALF_PI` is ``pi/2`` as the sum of 2 floats. Next to the pole at ``pi/2``, the rounding error of ``pi/2`` as 1
# float is not small against the distance to that pole.
_DD_HALF_PI = DoubleDouble(0.5 * DD_PI.hi, 0.5 * DD_PI.lo)


class SecantParamConditions(ParamConditionsEnum):
    """`SecantParamConditions` holds the conditions on the parameters of `Secant`."""

    N_IS_NON_NEGATIVE_INTEGER = r"$\param{n}$ is an integer of at least 0"
    NUMBER_OF_POLES_IS_LIMITED = rf"$\param{{n}} \le 2^{{20}} + 1$, {c_range_too_narrow_reason()}"
    LEVEL_IS_AWAY_FROM_VALLEY_BOTTOMS = (
        r"$\param{d} \ge 2^{-40}$, so that the level lies above the bottom of the valleys, "
        rf"{c_range_too_narrow_reason()}"
    )
    ROOT_NEXT_TO_UPPER_BOUND_IS_INSIDE_INTERVAL = (
        r"$0 < \param{d2} < \frac{\pi}{2}$ and $(1 + \param{d}) \sin(\param{d2}) < 1$, so that the root next to the "
        "upper bound lies inside the interval"
    )
    UPPER_BOUND_IS_AWAY_FROM_POLE = (
        r"$\param{d2} \ge 2^{-30}$, and $\param{d2} \ge 2^{-20}$ for $\param{n} > 32$, so that the upper bound lies "
        rf"away from the pole at $\frac{{\pi}}{{2}}$, {c_range_too_narrow_reason()}"
    )


class Secant(Formula):
    """`Secant` is ``sec(u) - (1 + d)`` on ``[-n*pi, pi/2 - d2]``, with ``u`` equal to x, shifted or stretched.

    ``sec(u) = 1/cos(u)`` has a pole at every odd multiple of ``pi/2``. Between the poles, valleys whose lowest value is
    1 alternate with upside-down valleys whose highest value is -1.

    The secant has no root of its own, and the level ``1 + d`` gives it 2 roots in each valley.

    - ``n`` is the number of poles in the interval, a whole number from 0 to 2^20 + 1. The interval holds ``n + 1``
      roots. It starts at the bottom of a valley for an even ``n``, and at the top of an upside-down valley for an odd
      ``n``.
    - ``d`` is the distance of the level above 1, the lowest value in a valley. It is at least 2^-40.
    - ``d2`` is the distance from the upper bound to the pole at ``pi/2``. The root next to the upper bound,
      ``r = arccos(1/(1 + d))``, lies further from that pole than the upper bound does. ``d2`` is at least 2^-30, and at
      least 2^-20 with more than 32 poles in the interval.

    ``c`` moves the root next to the upper bound to ``x = r + c``. ``u`` is x, shifted for ``c >= 0`` and stretched
    about ``pi/2`` for ``c < 0``, so that the pole at ``pi/2`` never moves into the interval.

    f is finite on the whole interval, because no float lies exactly on a pole. The exception is a ``c`` that moves the
    root next to the upper bound past that bound, or a pole past the lower bound: f is then NaN, so the calibrated range
    of ``c`` holds no such value.

    References:
        - NIST Digital Library of Mathematical Functions, §4.14, for the definition. https://dlmf.nist.gov/4.14
    """

    number = (2, 5, 5)
    name = "Secant"
    stable_id = "hzcrpnm2"
    param_names = ("n", "d", "d2")
    param_conditions = (SecantParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float, d2: float) -> float:
        """Evaluate ``sec(u) - sec(r)``, as a product where the subtraction would cancel.

        The product is ``2*sin((u + r)/2)*sin((u - r)/2)*sec(u)*sec(r)``, which equals the difference. Next to the root,
        only the product keeps full precision. Far from the root, the product's other factors enlarge the rounding error
        of ``u - r``, so the function subtracts the 2 secants there.

        Each secant is computed as the reciprocal of the sine of the distance to the pole at ``pi/2``, which keeps full
        precision next to that pole.
        """
        r = smallest_positive_root_of_secant_minus_level(d)
        distance_from_root_to_pole = (_DD_HALF_PI.hi - r) + _DD_HALF_PI.lo

        # --- position of x and check of c -------
        # f is NaN for a c that moves the root next to the upper bound past that bound, or a pole past the lower bound,
        # because the interval then holds a different number of roots or poles.
        #
        # With 1 root or pole more or less, f has the same sign at both bounds, which ends the c-range. In some test
        # problems, the range of c with equal signs is extremely narrow, so the search for the c-range could step over
        # it.
        if c >= 0.0:
            stretch_factor = 1.0
            distance_from_u_to_pole = (_DD_HALF_PI.hi - x) + c + _DD_HALF_PI.lo
            # c is allowed as long as the root next to the upper bound stays inside the interval
            is_c_allowed = c <= distance_from_root_to_pole - d2
        else:
            stretch_factor = distance_from_root_to_pole / (distance_from_root_to_pole - c)
            distance_from_u_to_pole = ((_DD_HALF_PI.hi - x) + _DD_HALF_PI.lo) * stretch_factor
            # c is allowed as long as the leftmost pole, at x = pi/2 - n*pi/stretch_factor, stays inside the interval.
            # For n = 0, the condition rejects only a stretch_factor below about 1e-16, which could round
            # distance_from_u_to_pole to 0.
            is_c_allowed = (2.0 * n + 1.0) * (1.0 - stretch_factor) < 1.0

        # --- function value ---------------------
        if is_c_allowed:
            # distance_from_u_to_pole is above 0 on the whole interval, and no float above 0 is a multiple of pi, so
            # sin(distance_from_u_to_pole) is never 0
            sec_u = 1.0 / math.sin(distance_from_u_to_pole)
            sec_r = 1.0 / math.sin(distance_from_root_to_pole)
            if can_subtract_without_cancellation(sec_u, sec_r):
                return sec_u - sec_r
            else:
                half_offset = 0.5 * offset_from_root(x, c, r) * stretch_factor
                # Both sines of the product contain the rounding error of half_offset. At the bottom of a valley, where
                # f is flat, the effects of that error on the 2 sines cancel. Far from 0, rounding ``r + half_offset``
                # to 1 float would change only 1 of the sines, and nothing would cancel that change, so the sum is
                # computed as a double-double.
                _, sin_of_half_sum = cosine_and_sine_of_double_double(two_sum(r, half_offset))
                return 2.0 * sin_of_half_sum * math.sin(half_offset) * sec_u * sec_r
        else:
            return math.nan

    def interval_bounds(self, n: float, d: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-n*pi, pi/2 - d2]``."""
        return (-n * math.pi, 0.5 * math.pi - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes, which differ in the number of poles in the interval and in the height of the level.

        - Half a valley, and a root low on its side: ``n = 0``, with ``d`` from 2^-40 to 1/4 and ``d2`` from 2^-30
          to 1.
        - Half a valley, and a root on its side: ``n = 0``, with ``d`` from 1/4 to 2^25 and ``d2`` from 2^-30 to 1/2.
        - A few poles and a low level: ``n`` from 1 to 32, with ``d`` from 2^-20 to 2^-4 and ``d2`` from 2^-30 to 1/4.
        - Many poles and a low level: odd ``n`` from 33 to 2^20 + 1, with ``d`` from 2^-20 to 2^-4 and ``d2`` from 2^-20
          to 1/4. An even ``n`` gives easier test problems at such a level.
        - Poles and a higher level: ``n`` from 1 to 2^20, with ``d`` from 1/4 to 2^20 and ``d2`` from 2^-20 to 1/4.

        ``d`` stops at 2^25, where the root lies only about 2^-25 from the pole, because the upper bound has to lie
        between the root and the pole. `check_param_tuple_validity` drops the tuples whose root does not lie below the
        upper bound.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -40.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -30.0, 0.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The interval holds half a valley, and the root lies low on its side, down to extremely close to "
                    "the bottom. The closer the root is to the bottom, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -2.0, 25.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -30.0, -1.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The interval holds half a valley, and the root lies on its steep side, up to extremely close to "
                    "the pole."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 5.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -20.0, -4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -30.0, -2.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The interval holds a few valleys and poles, and the level lies just above the bottom of the "
                    "valleys."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 5.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("d", -20.0, -4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -20.0, -2.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The interval holds many valleys and poles, and the level lies just above the bottom of the "
                    "valleys. The number of poles is odd, so the interval starts at the top of an upside-down valley."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -2.0, 20.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -20.0, -2.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The interval holds from a few to many poles, and the level lies higher up the valleys, up to "
                    "extremely high."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SecantParamConditions
        if not (n >= 0.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_NON_NEGATIVE_INTEGER)
        elif not n <= 2.0**20 + 1.0:
            return ParamTupleValidity.new_invalid(conditions.NUMBER_OF_POLES_IS_LIMITED)
        elif not d >= 2.0**-40:
            return ParamTupleValidity.new_invalid(conditions.LEVEL_IS_AWAY_FROM_VALLEY_BOTTOMS)

        # In exact arithmetic, the root lies below the upper bound exactly when (1 + d)*sin(d2) < 1. Comparing the
        # floats also rejects a d so large, or a d2 so small, that the root or the upper bound rounds to the pole.
        upper_bound = 0.5 * math.pi - d2
        if not (d2 > 0.0 and smallest_positive_root_of_secant_minus_level(d) < upper_bound < 0.5 * math.pi):
            return ParamTupleValidity.new_invalid(conditions.ROOT_NEXT_TO_UPPER_BOUND_IS_INSIDE_INTERVAL)
        elif not d2 >= 2.0**-30 or (n > 32.0 and not d2 >= 2.0**-20):
            return ParamTupleValidity.new_invalid(conditions.UPPER_BOUND_IS_AWAY_FROM_POLE)
        else:
            return ParamTupleValidity.new_valid()

    # At d = 1, the level is 2 and the root is pi/3, which lies pi/6 from the pole at pi/2.
    test_cases = (
        FormulaTestCase.value(params={"n": 2.0, "d": 1.0, "d2": 0.25}, x=math.pi / 3.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"n": 2.0, "d": 1.0, "d2": 0.25}, x=0.0, c=0.0, expected=-1.0),
        # the top of the upside-down valley between the 2 poles
        FormulaTestCase.value(params={"n": 2.0, "d": 1.0, "d2": 0.25}, x=-math.pi, c=0.0, expected=-3.0),
        FormulaTestCase.value(
            params={"n": 2.0, "d": 1.0, "d2": 0.25}, x=0.25 * math.pi, c=0.0, expected=math.sqrt(2.0) - 2.0
        ),
        # a positive c shifts x
        FormulaTestCase.value(params={"n": 2.0, "d": 1.0, "d2": 0.25}, x=0.25, c=0.25, expected=-1.0),
        # c = -pi/30 stretches x about pi/2 by the factor 5/6, so x = -pi/10 is u = 0, and the root lies at 3*pi/10
        FormulaTestCase.value(
            params={"n": 2.0, "d": 1.0, "d2": 0.25}, x=-0.1 * math.pi, c=-math.pi / 30.0, expected=-1.0
        ),
        FormulaTestCase.value(
            params={"n": 2.0, "d": 1.0, "d2": 0.25}, x=0.3 * math.pi, c=-math.pi / 30.0, expected=0.0, atol=1e-14
        ),
        # c moves the root next to the upper bound past that bound
        FormulaTestCase.value(params={"n": 2.0, "d": 1.0, "d2": 0.25}, x=0.0, c=0.3, expected=math.nan),
        # c moves the leftmost pole past the lower bound, which needs a stretch factor of 4/5 or less
        FormulaTestCase.value(params={"n": 2.0, "d": 1.0, "d2": 0.25}, x=0.0, c=-0.14, expected=math.nan),
        # with no pole in the interval, only a stretch factor of about 0 gives NaN
        FormulaTestCase.value(
            params={"n": 0.0, "d": 1.0, "d2": 0.25}, x=0.0, c=-math.pi / 6.0, expected=math.sqrt(2.0) - 2.0
        ),
        FormulaTestCase.value(params={"n": 0.0, "d": 1.0, "d2": 0.25}, x=0.0, c=-1e300, expected=math.nan),
        FormulaTestCase.invalid(params={"n": -1.0, "d": 1.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n": 1.5, "d": 1.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n": 2.0**20 + 2.0, "d": 1.0, "d2": 0.25}),  # too many poles
        FormulaTestCase.invalid(params={"n": 2.0, "d": 0.0, "d2": 0.25}),  # the level at the bottom of the valleys
        FormulaTestCase.invalid(params={"n": 2.0, "d": 2.0**-41, "d2": 0.25}),  # the level too close to that bottom
        FormulaTestCase.invalid(params={"n": 2.0, "d": 1.0, "d2": 0.0}),  # the pole on the upper bound
        FormulaTestCase.invalid(params={"n": 2.0, "d": 1.0, "d2": 0.75}),  # the root above the upper bound
        FormulaTestCase.invalid(params={"n": 2.0, "d": 1.0, "d2": 2.0**-60}),  # the upper bound rounds to the pole
        FormulaTestCase.invalid(params={"n": 2.0, "d": 2.0**60, "d2": 2.0**-61}),  # the root rounds to the pole
        FormulaTestCase.invalid(params={"n": 2.0, "d": 1.0, "d2": 2.0**-31}),  # the upper bound too close to the pole
        FormulaTestCase.invalid(params={"n": 33.0, "d": 1.0, "d2": 2.0**-21}),  # the same, with many poles
        FormulaTestCase.interval_bounds(
            params={"n": 2.0, "d": 1.0, "d2": 0.25}, expected=(-2.0 * math.pi, 0.5 * math.pi - 0.25)
        ),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# `Secant.parametrized_fun` calls this function, so numba compiles it, and numba cannot compile a method.
@numba.njit
def smallest_positive_root_of_secant_minus_level(d: float) -> float:
    """Return the smallest positive root of ``sec(x) - (1 + d)``, which is ``arccos(1/(1 + d))``, for ``d > 0``.

    The root is computed as ``atan(sqrt(d*(2 + d)))``, because ``1/(1 + d)`` loses the digits of a small ``d``.
    """
    return math.atan(math.sqrt(d * (2.0 + d)))


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SecantPresentation(FormulaPresentation, formula=Secant):
    """This class declares what a reader sees of `Secant`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The number of poles in the interval, which holds $\param{n} + 1$ roots. The interval starts at the "
                r"bottom of a valley for an even $\param{n}$, and at the top of an upside-down valley for an odd "
                r"$\param{n}$."
            ),
        ),
        ParamPresentation(
            "d", latex_symbol="d", meaning="The distance of the level above 1, the lowest value in a valley."
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning=r"The distance from the upper bound to the pole at $\frac{\pi}{2}$."
        ),
    )
    definitions = (
        (
            r"\tmp{u}",
            r"\begin{cases} \x - \c & \text{for}\: \c \ge 0 \\ \frac{\pi}{2} - \frac{\frac{\pi}{2} - \x}{1 - \c / "
            r"\arcsin\left(\frac{1}{1 + \param{d}}\right)} & \text{for}\: \c < 0 \end{cases}",
        ),
    )
    expression = r"\sec(\tmp{u}) - (1 + \param{d})"
    interval = r"\left[-\param{n} \pi, \frac{\pi}{2} - \param{d2}\right]"
    summary = (
        "The secant minus a level. Its poles separate valleys from upside-down valleys, and only the valleys reach the "
        "level, so only they hold roots. At each pole, the function changes sign without a root."
    )
    notes = (
        r"$\sec(\x) = \frac{1}{\cos(\x)}$ has no root of its own: it is at least 1 in its valleys, and at most $-1$ in "
        r"its upside-down valleys. The level $1 + \param{d}$ gives it 2 roots in each valley.",
        r"The root next to the upper bound lies at $\x = r + \c$, with $r = \arccos\left(\frac{1}{1 + \param{d}}"
        r"\right)$. For every $\c$, it is the same point of the curve.",
        r"For $\c < 0$, a shift by $\c$ would move the pole at $\frac{\pi}{2}$ toward the upper bound, so $\x$ is "
        r"stretched about that pole, which then stays at $\x = \frac{\pi}{2}$. "
        r"$\arcsin\left(\frac{1}{1 + \param{d}}\right)$ is the distance from $r$ to that pole.",
        r"A $\c$ that moves the root next to the upper bound past that bound, or a pole past the lower bound, is not "
        r"used, because the interval would then hold a different number of roots or poles.",
        r"Where $\sec(\tmp{u})$ and the level nearly cancel, $f$ is computed as $$\frac{2 \sin\left(\frac{\tmp{u} + "
        r"r}{2}\right) \sin\left(\frac{\tmp{u} - r}{2}\right)}{\cos(\tmp{u}) \cos(r)},$$ which keeps full precision "
        r"next to $\tmp{u} = r$. No $\x$ lies exactly on a pole in float64, so $f$ is always finite.",
        r"The recipes take no $\param{d}$ above $2^{25}$, at which the root lies only about $2^{-25}$ from the pole, "
        r"because the upper bound has to lie between the root and the pole.",
    )
    effect_of_c = ShiftsOrStretchesX()
