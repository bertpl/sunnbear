"""This formula is the Weierstrass elliptic function minus its value at the first root, ``p(u) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    shifted_or_stretched_position_and_offsets,
)
from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import (
    LOWEST_ABS_FUNCTION_VALUE,
    offset_from_root,
    weierstrass_p_difference,
)

from .helpers import (
    HIGHEST_N_PERIODS,
    LATTICE_NOTE,
    Q1_MEANING,
    Q1_OF_SQUARE_LATTICE,
    WEIERSTRASS_P_DEFINITIONS,
    argument_moved_off_poles,
    argument_moved_off_poles_note,
)

# This is p(1), the value at the lowest point, for `Q1_OF_SQUARE_LATTICE`.
_LOWEST_VALUE_OF_SQUARE_LATTICE = math.gamma(0.25) ** 4 / (32.0 * math.pi)

# With the root at this distance from the pole, the lower bound still fits between them with a wide enough range of
# ``c``. With the root closer to the lowest point than this, a tiny change of ``c`` already changes the number of roots
# in the interval.
_LOWEST_DISTANCE_FROM_POLE_AND_LOWEST_POINT = 2.0**-20


class WeierstrassEllipticFunctionParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `WeierstrassEllipticFunction`."""

    Q1_IS_BETWEEN_0_AND_1 = r"$0 < \param{q1} < 1$, because the nome $1 - \param{q1}$ lies between 0 and 1"
    N_IS_INTEGER_IN_RANGE = (
        r"$\param{n}$ is an integer from 0 to $2^{36}$, so that $\x$ stays below $2^{50}$, up to which the formula can "
        r"compute $\fn{\wp}$"
    )
    FIRST_ROOT_LIES_BETWEEN_POLE_AND_LOWEST_POINT = (
        r"$2^{-20} \le |\param{d}| \le 1 - 2^{-20}$, so that the first root lies between the pole at 0 and the lowest "
        r"point at 1: far enough from the pole for the lower bound to fit between them, and away from the lowest "
        rf"point, {c_range_too_narrow_reason()}"
    )
    LOWER_BOUND_LIES_BETWEEN_POLE_AND_FIRST_ROOT = (
        r"$0 < \param{d1} < \tmp{r}$, so that the lower bound lies between the pole at 0 and the first root"
    )
    D2_IS_BETWEEN_0_AND_2_AND_FUNCTION_IS_NEGATIVE_AT_UPPER_BOUND = (
        r"$\tmp{r} < \param{d2} < 2 - \tmp{r}$, so that the upper bound lies further than $\tmp{r}$ from both "
        r"poles next to it, where $f$ is negative, for $\c = 0$"
    )
    VALUES_AT_LOWEST_POINTS_ARE_SQUARABLE = (
        r"$f$ is at most $-10^{-150}$ at its lowest points, because some solvers square its values, and the square of "
        r"a smaller value could underflow. So for a tiny $\param{q1}$, the root lies close to a pole, not in the flat "
        r"part of a valley"
    )


class WeierstrassEllipticFunction(Formula):
    """`WeierstrassEllipticFunction` is ``p(u) - p(r)`` on ``[d1, 2*n + d2]``, with ``p`` the Weierstrass function.

    ``p(x)`` is ``1/x^2`` plus the sum of ``1/(x - w)^2 - 1/w^2`` over the points ``w`` of a lattice, except 0; the
    module `helpers` describes the lattice.

    ``p`` has the period 2 and a double pole at each even number, where it rises to infinity on both sides. Between 2
    poles it is a valley, whose lowest point is the odd number.

    - ``q1`` is the distance of the nome to 1, between 0 and 1.

      For a ``q1`` close to 1, the function is close to a squared cosecant. As ``q1`` nears 0, the poles get narrow,
      which means that the function falls close to its lowest value at a short distance from them, and the valleys
      between them get wide and flat.
    - ``n`` is the number of poles in the interval, an integer from 0 to 2^36. A tuple is valid only if the function is
      negative at the upper bound, so the interval holds ``2*n + 1`` roots.
    - ``d`` places the first root between the pole at 0 and the lowest point at 1. For ``d > 0``, the root lies at a
      distance ``d`` right of the pole: ``r = d``. For ``d < 0``, it lies at a distance ``-d`` left of the lowest point:
      ``r = 1 + d``.

      The root lies at least 2^-20 from both the pole and the lowest point.
    - ``d1`` is the lower bound, so also its distance to the pole at 0.
    - ``d2`` is the distance from the last pole to the upper bound. At 1, the interval ends at a lowest point.

    The roots lie at a distance ``r`` on either side of each pole, for ``c = 0``. ``c`` moves the first root to
    ``x = r + c``, in 1 of 2 ways:

    - for ``n > 0`` or ``c <= 0``, ``c`` shifts x: ``u = x - c``;
    - for ``n = 0`` and ``c > 0``, ``c`` stretches x about the pole at 0. A shift could move that pole into the
      interval, which would add roots without changing the signs at the bounds, because ``p`` rises to infinity on both
      sides of a pole.

    `argument_moved_off_poles` keeps the argument of ``p`` at least 2^-60 from every pole, so that the function is
    finite at every x. `weierstrass_p_difference` computes the difference as a product with a factor that is 0 at the
    root, so that nothing cancels next to a root, also where it lies close to a lowest point.

    References:
        - NIST Digital Library of Mathematical Functions, §23.2(ii), equation 23.2.4 for the definition.
          https://dlmf.nist.gov/23.2
    """

    number = (2, 7, 12, 1)
    name = "Weierstrass elliptic function ℘"
    stable_id = "pzxrf19q"
    param_names = ("q1", "n", "d", "d1", "d2")
    param_conditions = (WeierstrassEllipticFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, q1: float, n: float, d: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)``."""
        if d > 0.0:
            r = d
        else:
            r = 1.0 + d
        if n == 0.0:
            u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        else:
            u, offset = x - c, offset_from_root(x, c, r)
        argument = argument_moved_off_poles(u)
        # where the argument is moved off the pole at 0, its offset from the root changes too
        return weierstrass_p_difference(argument, offset + (argument.hi - u), r, q1)

    def interval_bounds(self, q1: float, n: float, d: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[d1, 2*n + d2]``."""
        return (d1, 2.0 * n + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 4 with 1 root, at different places in its valley, and 1 with poles in the interval.

        - Next to a pole: ``d`` from 2^-20 to 2^-4, with ``q1`` from 0.1 to 1.
        - In a wide valley: ``d`` from 0.1 to 0.9, with ``q1`` from 0.2 to 1.
        - In a valley with a flat bottom: ``q1`` from 2^-20 to 1/8, with ``d`` from 2^-20 to 1.
        - Next to the lowest point: ``d`` from -1/8 to -2^-20, with ``q1`` from 0 to 1.
        - Across poles: ``n`` from 1 to 2^20, with ``q1`` from 2^-20 to 1/4 and ``d`` from 2^-20 to 1.

        ``d1`` goes down to 2^-30, and to 2^-20 in the recipes next to the lowest point and across poles. ``d2`` goes
        from 0 to 2 in the recipes next to a pole and in a wide valley, and is 1 in the others.

        The ends 0 and 1 of ``q1`` are not valid, nor are the ends 0 and 2 of ``d2``. Many other tuples are not valid
        either, for 1 of 3 reasons:

        - the lower bound does not lie left of the root;
        - ``d = 1`` puts the root at the lowest point;
        - a tiny ``q1`` makes the valley so flat that the formula hardly falls below 0.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q1", 0.1, 1.0, 0.1),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, -4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -30.0, -10.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", 0.0, 2.0, 0.25),
                ),
                n_tuples=110,
                summary=(
                    "The root lies close to a pole, and the lower bound closer still. The closer the bound to the "
                    "pole, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q1", 0.2, 1.0, 0.05),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", 0.1, 0.9, 0.1),
                    ParamAxis("d1", -30.0, -4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", 0.0, 2.0, 0.25),
                ),
                n_tuples=120,
                summary=(
                    "The root lies in a valley between 2 poles, whose bottom is round for the smallest nomes and "
                    "nearly flat for the largest."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q1", -20.0, -3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -30.0, -4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", 1.0, 1.0, 1.0),
                ),
                n_tuples=300,
                summary=(
                    "The root lies beside a narrow pole, up to extremely narrow, and the interval reaches to the "
                    "middle of the wide valley with its flat bottom. The narrower the pole, the harder the test "
                    "problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q1", 0.0, 1.0, 0.01),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, -3.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("d1", -20.0, -4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", 1.0, 1.0, 1.0),
                ),
                n_tuples=110,
                summary=(
                    "The root lies close to the lowest point of a valley. The closer, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q1", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -20.0, -4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", 1.0, 1.0, 1.0),
                ),
                n_tuples=370,
                summary=(
                    "The interval holds from 1 to extremely many narrow poles, with 2 roots in each whole valley. The "
                    "narrower the poles, the harder the test problems. With more poles than here, the "
                    "difficulty levels off."
                ),
            ),
        )

    def check_param_tuple_validity(self, q1: float, n: float, d: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = WeierstrassEllipticFunctionParamConditions
        if not 0.0 < q1 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.Q1_IS_BETWEEN_0_AND_1)
        elif not (0.0 <= n <= HIGHEST_N_PERIODS and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)

        lowest_distance = _LOWEST_DISTANCE_FROM_POLE_AND_LOWEST_POINT
        if not lowest_distance <= abs(d) <= 1.0 - lowest_distance:
            return ParamTupleValidity.new_invalid(conditions.FIRST_ROOT_LIES_BETWEEN_POLE_AND_LOWEST_POINT)

        if d > 0.0:
            r = d
        else:
            r = 1.0 + d
        if not 0.0 < d1 < r:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_LIES_BETWEEN_POLE_AND_FIRST_ROOT)

        params = (q1, n, d, d1, d2)
        _, upper_bound = self.interval_bounds(*params)
        if not (0.0 < d2 < 2.0 and self.parametrized_fun(upper_bound, 0.0, *params) < 0.0):
            return ParamTupleValidity.new_invalid(
                conditions.D2_IS_BETWEEN_0_AND_2_AND_FUNCTION_IS_NEGATIVE_AT_UPPER_BOUND
            )

        # checking the lowest point at 1 is enough, because the function has the period 2
        value_at_lowest_point = self.parametrized_fun(1.0, 0.0, *params)
        if not value_at_lowest_point <= -LOWEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.VALUES_AT_LOWEST_POINTS_ARE_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(
            params={"q1": 0.5, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 1.0}, x=0.5, c=0.0, expected=0.0
        ),
        FormulaTestCase.value(
            params={"q1": 0.5, "n": 0.0, "d": -0.25, "d1": 0.125, "d2": 1.0}, x=0.75, c=0.0, expected=0.0
        ),
        # c = -1/4 shifts x, so x = 1/4 is u = 1/2; c = 1/4 stretches x about the pole at 0, so x = 3/4 is u = 1/2
        FormulaTestCase.value(
            params={"q1": 0.5, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 1.0}, x=0.25, c=-0.25, expected=0.0
        ),
        FormulaTestCase.value(
            params={"q1": 0.5, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 1.0}, x=0.75, c=0.25, expected=0.0
        ),
        # p(1/2) = (1 + sqrt(2))*p(1) for a square lattice
        FormulaTestCase.value(
            params={"q1": Q1_OF_SQUARE_LATTICE, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 1.0},
            x=1.0,
            c=0.0,
            expected=-math.sqrt(2.0) * _LOWEST_VALUE_OF_SQUARE_LATTICE,
            rtol=1e-14,
        ),
        # c = 1/2 stretches x by the factor 1/2, so x = 2 is u = 1
        FormulaTestCase.value(
            params={"q1": Q1_OF_SQUARE_LATTICE, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 1.0},
            x=2.0,
            c=0.5,
            expected=-math.sqrt(2.0) * _LOWEST_VALUE_OF_SQUARE_LATTICE,
            rtol=1e-14,
        ),
        # with a pole in the interval, c = 1/2 shifts x, so x = 3.5 is u = 3, a lowest point
        FormulaTestCase.value(
            params={"q1": Q1_OF_SQUARE_LATTICE, "n": 1.0, "d": 0.5, "d1": 0.125, "d2": 1.0},
            x=3.5,
            c=0.5,
            expected=-math.sqrt(2.0) * _LOWEST_VALUE_OF_SQUARE_LATTICE,
            rtol=1e-14,
        ),
        # at the poles at 2 and 0, the function is evaluated 2^-60 right of the pole, where it is close to 1/(2^-60)^2
        FormulaTestCase.value(
            params={"q1": 0.5, "n": 1.0, "d": 0.5, "d1": 0.125, "d2": 1.0},
            x=2.0,
            c=0.0,
            expected=2.0**120,
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"q1": 0.5, "n": 1.0, "d": 0.5, "d1": 0.125, "d2": 1.0},
            x=0.25,
            c=0.25,
            expected=2.0**120,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"q1": 0.0, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 1.0, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": -1.0, "d": 0.5, "d1": 0.125, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.5, "d": 0.5, "d1": 0.125, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 2.0**37, "d": 0.5, "d1": 0.125, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 0.0, "d1": 0.125, "d2": 1.0}),
        # the first root at the lowest point, and at the pole at 0
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 1.0, "d1": 0.125, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": -1.0, "d1": 0.125, "d2": 1.0}),
        # the first root closer than 2^-20 to the pole at 0, then to the lowest point, with a negative and with a
        # positive d
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 2.0**-21, "d1": 2.0**-30, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": -(2.0**-21), "d1": 0.125, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 1.0 - 2.0**-21, "d1": 0.125, "d2": 1.0}),
        # the lower bound at the pole at 0, and a root on the lower and on the upper bound
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 0.5, "d1": 0.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 0.5, "d1": 0.5, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 0.5}),
        # a positive value at both bounds, and another pole in the interval
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 1.75}),
        FormulaTestCase.invalid(params={"q1": 0.5, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 3.0}),
        # the function falls too little below 0
        FormulaTestCase.invalid(params={"q1": 0.005, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 1.0}),
        # q1 is so small that f is above -10^-150 at its lowest points
        FormulaTestCase.invalid(params={"q1": 0.01, "n": 0.0, "d": 0.5, "d1": 0.125, "d2": 1.0}),
        FormulaTestCase.interval_bounds(
            params={"q1": 0.5, "n": 2.0, "d": 0.5, "d1": 0.125, "d2": 1.25}, expected=(0.125, 5.25)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class WeierstrassEllipticFunctionPresentation(FormulaPresentation, formula=WeierstrassEllipticFunction):
    """This class declares what a reader sees of `WeierstrassEllipticFunction`."""

    param_presentations = (
        ParamPresentation(
            "q1",
            latex_symbol="q_1",
            meaning=Q1_MEANING + r" The closer $\param{q1}$ is to 0, the narrower the poles, and the wider and flatter "
            "the bottom of the valleys.",
        ),
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=r"The number of poles in the interval, which holds $2 \param{n} + 1$ roots.",
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"Places the first root, at $\c = 0$. Above 0, it is the distance from the pole at 0 to the root; "
            r"below 0, $-\param{d}$ is the distance from the root to the lowest point at 1.",
        ),
        ParamPresentation(
            "d1",
            latex_symbol="d_1",
            meaning="The lower bound of the interval, which is also its distance to the pole at 0.",
        ),
        ParamPresentation(
            "d2",
            latex_symbol="d_2",
            meaning="The distance from the last pole to the upper bound. At 1, the interval ends at a lowest point.",
        ),
    )
    definitions = (
        *WEIERSTRASS_P_DEFINITIONS,
        (
            r"\tmp{r}",
            r"\begin{cases} \param{d} & \text{for}\: \param{d} > 0 \\ 1 + \param{d} & \text{for}\: \param{d} < 0 "
            r"\end{cases}",
        ),
        (
            r"\tmp{u}",
            r"\begin{cases} \frac{\tmp{r}}{\tmp{r} + \c} \x & \text{for}\: \param{n} = 0 \text{ and } \c > 0 \\ "
            r"\x - \c & \text{otherwise} \end{cases}",
        ),
    )
    expression = r"\fn{\wp}(\tmp{u}) - \fn{\wp}(\tmp{r})"
    interval = r"[\param{d1}, 2 \param{n} + \param{d2}]"
    summary = (
        "The Weierstrass elliptic function minus a level. This periodic function, the basis of all elliptic functions, "
        "has a double pole in every period, where it rises to infinity on both sides, and between 2 poles it is a "
        "valley. The interval lies in 1 valley and holds 1 root, or reaches across poles and holds more."
    )
    notes = (
        LATTICE_NOTE,
        r"$\fn{\wp}$ has the period 2, and its lowest points are the odd numbers. At $\c = 0$, the roots lie at a "
        r"distance $\tmp{r}$ on either side of each pole.",
        r"The first root lies at $\x = \tmp{r} + \c$. For every $\c$, it is the same point of the curve: the point "
        r"that lies at $\x = \tmp{r}$ when $\c = 0$.",
        r"If the interval holds no pole, a positive $\c$ stretches $\x$ about the pole at 0 and does not shift it. A "
        r"shift could move that pole into the interval, which would add roots without changing the signs at the "
        r"bounds, because $\fn{\wp}$ rises to infinity on both sides of a pole.",
        argument_moved_off_poles_note(r"\tmp{u}"),
        r"The formula computes the difference of the 2 values of $\fn{\wp}$ as a product with a factor that is 0 at "
        r"the root, so that $f$ keeps full precision next to every root, also close to a lowest point.",
    )
    effect_of_c = OtherEffectOfC(
        sentence=(
            "Shifts the function along the x-axis, or stretches it about its pole at 0 when the interval holds no pole "
            "and the shift would move the pole at 0 toward the interval."
        )
    )
