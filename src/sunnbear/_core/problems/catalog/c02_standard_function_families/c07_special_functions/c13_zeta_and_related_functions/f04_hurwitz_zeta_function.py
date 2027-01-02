"""This formula is the Hurwitz zeta function minus its value at the root, ``zeta(u, q) - zeta(1 + d, q)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    distance_from_one_and_offset_from_root,
    shifted_or_stretched_position_and_offsets_note,
    shifts_or_stretches_x_note,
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
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    LOWEST_ABS_VALUE_AWAY_FROM_ROOTS,
    hurwitz_zeta_difference,
)

from .helpers import LOWEST_DISTANCE_OF_BOUND_FROM_POLE, LOWEST_DISTANCE_OF_ROOT_FROM_POLE

# A valid ``d1`` lies above this value, so that the interval lies above -2. Further left, `hurwitz_zeta_difference`
# loses accuracy, because the terms of its sum cancel.
_LOWEST_D1 = -3.0


class HurwitzZetaFunctionParamConditions(ParamConditionsEnum):
    """`HurwitzZetaFunctionParamConditions` holds the conditions on the parameters of `HurwitzZetaFunction`."""

    Q_IS_POSITIVE = r"$\param{q} > 0$"
    ROOT_IS_INSIDE_AND_POLE_OUTSIDE_INTERVAL = (
        r"$\param{d1} < \param{d} < \param{d2}$, all 3 with the same sign, so that the root lies inside the interval, "
        "and the pole outside it"
    )
    ROOT_IS_AWAY_FROM_POLE = (
        r"$|\param{d}| \ge 2^{-20}$, so that the root lies far enough from the pole for a bound to fit between them"
    )
    BOUNDS_ARE_AWAY_FROM_POLE = (
        r"$|\param{d1}| \ge 2^{-30}$ and $|\param{d2}| \ge 2^{-30}$, so that both bounds lie away from the pole, "
        rf"{c_range_too_narrow_reason()}"
    )
    D1_IS_NOT_TOO_LOW = r"$\param{d1} > -3$, because the sum that computes $\zeta$ loses accuracy further left"
    AT_POSITIVE_D_FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"for $\param{d} > 0$, $|f| \ge 2^{-1000}$ at the upper bound, for $\c = 0$, so that $f$ stays nonzero on both "
        "sides of the root"
    )
    AT_POSITIVE_D_VALUE_AT_UPPER_BOUND_IS_WITHIN_LIMIT = (
        r"for $\param{d} > 0$, $|f| \le 10^{150}$ at the upper bound, for $\c = 0$, so that $f$ stays far from overflow"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$f$ has opposite signs at the 2 bounds at $\c = 0$; for $\param{q} < 1$ and $\param{d} > 0$, the interval "
        "then leaves out the 2nd root, on the other side of the minimum"
    )


class HurwitzZetaFunction(Formula):
    """`HurwitzZetaFunction` is ``zeta(u, q) - zeta(1 + d, q)`` on the interval ``[1 + d1, 1 + d2]``.

    For ``x > 1``, ``zeta(x, q)`` is the sum of the terms ``(k + q)^-x`` over ``k = 0, 1, 2, ...``. It continues
    analytically to ``x < 1``.

    The function has a pole at 1, and its shape depends on the side of the pole and on ``q``:

    - right of the pole, it falls from infinity:
      - for ``q > 1``, to 0;
      - for ``q = 1``, to 1;
      - for ``q < 1``, to a minimum, after which it grows like the exponential ``q^-x``;
    - left of the pole, it falls to minus infinity at the pole; for a small ``q``, it first rises, and it rises higher
      the smaller ``q`` is.

    The parameters are:

    - ``q`` is the shift of the terms.
    - ``d`` is the signed distance from the pole to the root, at ``c = 0``. Its sign is the side of the pole on which
      the interval lies.
    - ``d1`` and ``d2`` are the signed distances from the pole to the lower and the upper bound.

    A tuple is valid only when f has opposite signs at the 2 bounds. For ``q < 1`` and ``d > 0``, f has a root on each
    side of the function's minimum, and this condition leaves 1 of them out of the interval.

    The root lies at least 2^-20 from the pole, and each bound at least 2^-30.

    ``c`` moves the root to ``x = 1 + d + c``. ``u`` is x with ``c`` applied:

    - where ``c`` and ``d`` have opposite signs, x is shifted;
    - where they have the same sign, x is stretched about the pole, so that the pole never moves into the interval.

    `distance_from_one_and_offset_from_root` computes ``u - 1`` and the offset from the root.
    `hurwitz_zeta_difference` computes the difference from ``u - 1`` and this offset, with full precision next to the
    root and next to the pole.

    References:
        - NIST Digital Library of Mathematical Functions, §25.11. https://dlmf.nist.gov/25.11
    """

    number = (2, 7, 13, 4)
    name = "Hurwitz zeta function"
    stable_id = "jawqbkzn"
    param_names = ("q", "d", "d1", "d2")
    param_conditions = (HurwitzZetaFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, q: float, d: float, d1: float, d2: float) -> float:
        """Evaluate ``zeta(u, q) - zeta(1 + d, q)``."""
        u_minus_1, offset = distance_from_one_and_offset_from_root(x, c, d)
        return hurwitz_zeta_difference(u_minus_1, offset, d, q)

    def interval_bounds(self, q: float, d: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[1 + d1, 1 + d2]``."""
        return (1.0 + d1, 1.0 + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 4 with the root right of the pole, and 1 with the root left of it.

        - Next to the pole, for ``q`` from 1 to 64: ``d`` from 2^-20 to 1/4, ``d1`` from 2^-30 to 1/16, and ``d2`` from
          32 to 2^40.
        - On the flat tail, for ``q`` from 1 to 10: ``d`` from 1 to 2^9, ``d1`` from 2^-10 to 1, and ``d2`` from 2^9 to
          2^40. ``d`` stops at 2^9, because a larger ``d`` hardly changes the difficulty.
        - On the growth right of the minimum, for ``q`` from 2^-20 to 2^-0.5: ``d`` from 1/4 to 64, ``d1`` from 2^-10 to
          1/2, and ``d2`` from 2 to 2^9.
        - Mostly between the pole and the minimum, for ``q`` from 2^-20 to 1/2: ``d`` from 2^-20 to 1/2, ``d1`` from
          2^-30 to 1/16, and ``d2`` from 2^-6 to 8. For a small ``q``, the minimum lies so close to the pole that the
          root can lie right of the minimum.
        - Left of the pole, for ``q`` from 2^-40 to 1/2: ``d`` from -1/2 to -2^-20, ``d1`` at -1, and ``d2`` from -1/8
          to -2^-30.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("q", 0.0, 6.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -30.0, -4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 5.0, 40.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The root lies next to the pole, on its right, and the interval reaches far to extremely far into "
                    "the flat tail. A larger shift hardly changes the difficulty."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q", 1.0, 10.0, 0.1),
                    ParamAxis("d", 0.0, 9.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d1", -10.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 9.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The root lies on the tail, up to where the function has nearly leveled off. The further out the "
                    "root and the wider the interval, the harder the test problems, until the difficulty levels off."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q", -20.0, -0.5, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -2.0, 6.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d1", -10.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 1.0, 9.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=260,
                summary=(
                    "In nearly all test problems, the root lies right of the minimum, on the exponential growth. The "
                    "further the interval reaches up that growth, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -30.0, -4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -6.0, 3.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=270,
                summary=(
                    "In most test problems, the root lies between the pole and the minimum, and the interval ends "
                    "before the function reaches the level again. In the others, the root lies right of the minimum."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("q", -40.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("d1", -1.0, -1.0, 1.0),
                    ParamAxis("d2", -30.0, -3.0, 0.5, ParamNotation.NEG_POW2),
                ),
                n_tuples=210,
                summary=(
                    "The root lies left of the pole, where the function falls to minus infinity. The smaller the "
                    "shift, the higher it rises before that fall."
                ),
            ),
        )

    def check_param_tuple_validity(self, q: float, d: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`.

        The rounded bounds are compared with the pole, so that a tuple with a bound that rounds to the pole is not
        valid.
        """
        conditions = HurwitzZetaFunctionParamConditions
        if not q > 0.0:
            return ParamTupleValidity.new_invalid(conditions.Q_IS_POSITIVE)

        lower, upper = self.interval_bounds(q, d, d1, d2)
        if d > 0.0:
            is_pole_outside = lower > 1.0
        else:
            is_pole_outside = upper < 1.0
        if not (d1 < d < d2 and is_pole_outside):
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_AND_POLE_OUTSIDE_INTERVAL)
        elif not abs(d) >= LOWEST_DISTANCE_OF_ROOT_FROM_POLE:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_AWAY_FROM_POLE)
        elif not min(abs(d1), abs(d2)) >= LOWEST_DISTANCE_OF_BOUND_FROM_POLE:
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_ARE_AWAY_FROM_POLE)
        elif not d1 > _LOWEST_D1:
            return ParamTupleValidity.new_invalid(conditions.D1_IS_NOT_TOO_LOW)

        abs_value_at_upper_bound = abs(self.parametrized_fun(upper, 0.0, q, d, d1, d2))
        if d > 0.0 and not abs_value_at_upper_bound >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.AT_POSITIVE_D_FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        elif d > 0.0 and not abs_value_at_upper_bound <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.AT_POSITIVE_D_VALUE_AT_UPPER_BOUND_IS_WITHIN_LIMIT)
        elif not self._has_opposite_signs_at_bounds(q, d, d1, d2):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # zeta(2, 1/2) = pi^2/2 and zeta(4, 1/2) = pi^4/6
        FormulaTestCase.value(params={"q": 0.5, "d": 1.0, "d1": 0.75, "d2": 3.0}, x=2.0, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"q": 0.5, "d": 1.0, "d1": 0.75, "d2": 3.0},
            x=4.0,
            c=0.0,
            expected=math.pi**4 / 6.0 - math.pi**2 / 2.0,
            rtol=1e-14,
        ),
        # c = 1 halves the distance of x from the pole, so x = 3 gives u = 2, and x = 7 gives u = 4
        FormulaTestCase.value(params={"q": 0.5, "d": 1.0, "d1": 0.75, "d2": 6.0}, x=3.0, c=1.0, expected=0.0),
        FormulaTestCase.value(
            params={"q": 0.5, "d": 1.0, "d1": 0.75, "d2": 6.0},
            x=7.0,
            c=1.0,
            expected=math.pi**4 / 6.0 - math.pi**2 / 2.0,
            rtol=1e-14,
        ),
        # c = -0.5 shifts x, so x = 3.5 gives u = 4; zeta(4, 1) - zeta(2, 1) = pi^4/90 - pi^2/6
        FormulaTestCase.value(
            params={"q": 1.0, "d": 1.0, "d1": 0.25, "d2": 8.0},
            x=3.5,
            c=-0.5,
            expected=math.pi**4 / 90.0 - math.pi**2 / 6.0,
            rtol=1e-14,
        ),
        # left of the pole, zeta(-1, 2) = -13/12 and zeta(0, 2) = -3/2
        FormulaTestCase.value(params={"q": 2.0, "d": -1.0, "d1": -2.5, "d2": -0.5}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"q": 2.0, "d": -1.0, "d1": -2.5, "d2": -0.5}, x=-1.0, c=0.0, expected=5.0 / 12.0, rtol=1e-13
        ),
        # c = 0.25 shifts x, and c = -0.25 divides the distance of x from the pole by 1.25; both give u = -1
        FormulaTestCase.value(
            params={"q": 2.0, "d": -1.0, "d1": -2.5, "d2": -0.5}, x=-0.75, c=0.25, expected=5.0 / 12.0, rtol=1e-13
        ),
        FormulaTestCase.value(
            params={"q": 2.0, "d": -1.0, "d1": -2.5, "d2": -0.5}, x=-1.5, c=-0.25, expected=5.0 / 12.0, rtol=1e-13
        ),
        FormulaTestCase.invalid(params={"q": 0.0, "d": 1.0, "d1": 0.75, "d2": 3.0}),
        FormulaTestCase.invalid(params={"q": 0.5, "d": 3.0, "d1": 0.75, "d2": 3.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"q": 1.0, "d": 1.0, "d1": 0.0, "d2": 3.0}),  # the lower bound on the pole
        FormulaTestCase.invalid(params={"q": 1.0, "d": 1.0, "d1": 2.0**-60, "d2": 3.0}),  # the lower bound rounds to 1
        # the root closer than 2^-20 to the pole, and a bound closer than 2^-30 to it
        FormulaTestCase.invalid(params={"q": 1.0, "d": 2.0**-21, "d1": 2.0**-30, "d2": 3.0}),
        FormulaTestCase.invalid(params={"q": 0.5, "d": -(2.0**-21), "d1": -1.0, "d2": -(2.0**-30)}),
        FormulaTestCase.invalid(params={"q": 1.0, "d": 1.0, "d1": 2.0**-31, "d2": 3.0}),
        FormulaTestCase.invalid(params={"q": 0.5, "d": -0.5, "d1": -1.0, "d2": -(2.0**-31)}),
        FormulaTestCase.invalid(params={"q": 0.5, "d": 1.0, "d1": 0.25, "d2": 3.0}),  # 2 roots inside the interval
        # q^-(1 + d2) is 2^660 at the upper bound for d2 = 32, and overflows float64 for d2 = 512
        FormulaTestCase.invalid(params={"q": 2.0**-20, "d": 1.0, "d1": 0.5, "d2": 32.0}),
        FormulaTestCase.invalid(params={"q": 2.0**-20, "d": 1.0, "d1": 0.5, "d2": 512.0}),
        # f is about -3^-641 at the upper bound
        FormulaTestCase.invalid(params={"q": 3.0, "d": 640.0, "d1": 1.0, "d2": 1024.0}),
        FormulaTestCase.invalid(params={"q": 2.0, "d": -1.0, "d1": -3.0, "d2": -0.5}),  # the lower bound at -2
        FormulaTestCase.invalid(params={"q": 2.0, "d": -1.0, "d1": -2.5, "d2": 0.5}),  # the pole inside the interval
        # the upper bound rounds to the pole
        FormulaTestCase.invalid(params={"q": 2.0, "d": -1.0, "d1": -2.5, "d2": -(2.0**-60)}),
        # the interval holds 2 roots, on both sides of the maximum of f left of the pole
        FormulaTestCase.invalid(params={"q": 2.0**-10, "d": -0.0625, "d1": -1.0, "d2": -(2.0**-10)}),
        FormulaTestCase.interval_bounds(
            params={"q": 0.5, "d": -0.25, "d1": -1.0, "d2": -0.0625}, expected=(0.0, 0.9375)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class HurwitzZetaFunctionPresentation(FormulaPresentation, formula=HurwitzZetaFunction):
    """This class declares what a reader sees of `HurwitzZetaFunction`."""

    param_presentations = (
        ParamPresentation(
            "q",
            latex_symbol="q",
            meaning=(
                "The shift of the terms of the sum. Below 1, the function grows exponentially to the right; at 1, it "
                "falls to 1, and above 1, to 0."
            ),
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                r"The signed distance from the pole at 1 to the root, at $\c = 0$. Its sign is the side of the pole on "
                "which the interval lies."
            ),
        ),
        ParamPresentation(
            "d1", latex_symbol="d_1", meaning="The signed distance from the pole at 1 to the lower bound."
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning="The signed distance from the pole at 1 to the upper bound."
        ),
    )
    definitions = (
        (
            r"\tmp{u}",
            r"\begin{cases} 1 + \frac{\param{d}}{\param{d} + \c} (\x - 1) & \text{for}\: \param{d} \c > 0 \\ \x - \c & "
            r"\text{for}\: \param{d} \c \le 0 \end{cases}",
        ),
    )
    expression = r"\zeta(\tmp{u}, \param{q}) - \zeta(1 + \param{d}, \param{q})"
    interval = r"[1 + \param{d1}, 1 + \param{d2}]"
    summary = (
        "The Hurwitz zeta function minus a level, on 1 side of its pole at 1. Right of the pole, the function falls "
        "from infinity to a nearly flat tail, or to a minimum from which it grows exponentially. Left of the pole, it "
        "falls to minus infinity."
    )
    notes = (
        r"$\zeta(\x, \param{q})$ is the Hurwitz zeta function. For $\x > 1$, it is the sum "
        r"$\sum_{k=0}^{\infty} \frac{1}{(k + \param{q})^{\x}}$, and it continues analytically to $\x < 1$.",
        r"For $\param{q} < 1$, the 1st term of the sum, $\param{q}^{-\x}$, grows with $\x$, while the other terms "
        r"fall. So the function has a minimum right of the pole, and takes each level above it twice.",
        "The domain of the formula is the side of the pole on which the root lies, so the end of the domain is the "
        "pole at 1.",
        shifts_or_stretches_x_note(),
        root_moves_by_c_note(r"1 + \param{d}"),
        shifted_or_stretched_position_and_offsets_note(root_latex=r"(1 + \param{d})"),
        r"The formula computes both values of $\zeta$ with the Euler-Maclaurin sum: the terms up to $k = 9$, and an "
        r"expansion of the rest of the sum. It subtracts the 2 values term by term. Next to the root, it computes each "
        r"difference in a form proportional to $\Delta$, so that $f$ keeps full precision there.",
    )
    effect_of_c = ShiftsOrStretchesX()
