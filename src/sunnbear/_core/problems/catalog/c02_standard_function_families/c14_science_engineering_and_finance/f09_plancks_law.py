"""This formula is Planck's law minus its value at the root, ``F(u) - F(r)`` with ``F(u) = u^3/(exp(u) - 1)``."""

import math

import numba

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    position_on_half_line_latex,
    shifted_or_stretched_position_and_offsets,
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
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS, expm1_minus_argument

# `_X_OF_MAXIMUM` is the x-value of the maximum of ``F``, the positive solution of ``x = 3*(1 - exp(-x))``, accurate to
# 1 unit in the last place.
_X_OF_MAXIMUM = 2.821439372122079

# `_LOWEST_DISTANCE_FROM_MAXIMUM` is the smallest distance from the maximum to the root. Closer to the maximum,
# candidate validation finds no range of ``c`` that is wide enough.
_LOWEST_DISTANCE_FROM_MAXIMUM = 2.0**-20


class PlancksLawParamConditions(ParamConditionsEnum):
    """`PlancksLawParamConditions` holds the conditions on the parameters of `PlancksLaw`."""

    D1_IS_AT_MOST_1 = r"$\param{d1} \le 1$, because a frequency can't be below 0"
    ROOT_IS_RIGHT_OF_0 = r"$\tmp{r} > 0$, so $\param{d} > -2.8214$, because a frequency can't be below 0"
    ROOT_IS_AWAY_FROM_MAXIMUM = (
        r"$|\param{d}| \ge 2^{-20}$, so that the root lies away from the maximum, "
        rf"{c_range_too_narrow_reason()}"
    )
    ROOT_IS_INSIDE_INTERVAL = (
        r"$\tmp{m} (1 - \param{d1}) < \tmp{r} < \tmp{m} + \param{d2}$, so that the root lies inside the interval"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$f$ has opposite signs at both bounds, for $\c = 0$, so that the interval doesn't hold the 2nd point of the "
        r"curve with the value $\fn{F}(\tmp{r})$, on the other side of the maximum"
    )
    FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$\fn{F}(\tmp{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root"
    )


class PlancksLaw(Formula):
    """`PlancksLaw` is ``F(u) - F(m + d)`` on ``[m*(1 - d1), m + d2]``, with ``m`` the x-value of the maximum of ``F``.

    ``F(u) = u^3/(exp(u) - 1)`` is Planck's law without its constant factor: the spectrum of the light that a hot body
    sends out, with ``u`` the frequency relative to the body's temperature. ``F`` rises from 0 as ``u^2``, has its
    maximum at ``m = 2.8214...``, and then falls about as fast as ``exp(-u)``.

    - ``d`` is the distance from the maximum to the root, at ``c = 0``: positive for a root right of the maximum, and
      negative for one left of it. ``d`` is above ``-m``, so that the root lies right of the frequency 0. ``abs(d)`` is
      at least 2^-20.

      Right of a root on the tail, ``abs(f)`` is at most ``F(m + d)``. A tuple is valid only when that value is at least
      `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`, so that f does not underflow to 0 there.
    - ``d1`` is the distance from the maximum to the lower bound, as a multiple of ``m``. It is at most 1, where the
      lower bound is the frequency 0. For a negative ``d1``, the interval starts right of the maximum.
    - ``d2`` is the distance from the maximum to the upper bound.

    ``F`` takes each value between 0 and its maximum at 2 points, 1 on each side of the maximum. A tuple is valid only
    when the function has opposite signs at the 2 bounds, so that the interval holds 1 of these points, the root.

    ``c`` moves the root to ``x = m + d + c``. ``u`` is x, shifted for ``c <= 0`` and stretched about 0 for ``c > 0``,
    because a shift by a positive ``c`` would reach negative frequencies; `shifted_or_stretched_position_and_offsets`
    computes ``u``.

    References:
        - Planck, M. (1901). Ueber das Gesetz der Energieverteilung im Normalspectrum. Annalen der Physik, 309(3),
          553-563. https://doi.org/10.1002/andp.19013090310
    """

    number = (2, 14, 9)
    name = "Planck's law"
    stable_id = "tq41vuqo"
    param_names = ("d", "d1", "d2")
    param_conditions = (PlancksLawParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with ``r = m + d``.

        Next to the root, the difference is computed as ``F(r)*(F(u)/F(r) - 1)``, from the offset ``q = u - r``:

        - ``F(u)/F(r)`` is ``(1 + s)^3/(1 + k*expm1(q))``, with ``s = q/r`` and ``k = 1/(1 - exp(-r))``;
        - so ``F(u)/F(r) - 1`` is ``(q*(3/r - k) + 3*s^2 + s^3 - k*(expm1(q) - q))/(1 + k*expm1(q))``.
        """
        r = _X_OF_MAXIMUM + d
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        planck_value_at_root = _planck_function(r)
        if abs(offset) > 1.0 or abs(offset) > 0.5 * r:
            # Further from the root, ``F(u)`` and ``F(r)`` differ enough to subtract them. The form in the `else` branch
            # fails there, because expm1(offset) overflows on a wide interval.
            return _planck_function(u) - planck_value_at_root
        else:
            # Next to the root, subtracting the 2 values would cancel their leading digits. The numerator is computed
            # from the offset and is 0 at the root, so f changes sign exactly there.
            k = -1.0 / math.expm1(-r)
            # This is 3/r - k. Its 2 terms nearly cancel next to the maximum, so it is computed from d, with the
            # equation m = 3*(1 - exp(-m)) of the maximum.
            first_order_factor = k * (-d - (3.0 - _X_OF_MAXIMUM) * math.expm1(-d)) / r
            s = offset / r
            numerator = offset * first_order_factor + s * s * (3.0 + s) - k * expm1_minus_argument(offset)
            return planck_value_at_root * numerator / (1.0 + k * math.expm1(offset))

    def interval_bounds(self, d: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[m*(1 - d1), m + d2]``."""
        return (_X_OF_MAXIMUM * (1.0 - d1), _X_OF_MAXIMUM + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: a root on each side of the maximum and close to it, on the tail, and on the rise.

        - Right of the maximum: ``d`` from 2^-20 to 1 and ``d2`` from 1/2 to 2^20, with the lower bound at the
          maximum.
        - Left of the maximum: ``d`` from -1/2 to -2^-20 and ``d1`` from 0 to 1, with the upper bound at the maximum.
        - On the tail: ``d`` from 1 to 2^8, ``d1`` from -2 to 1 and ``d2`` from 2^3 to 2^40. ``d`` stops at 2^8, because
          a larger ``d`` hardly changes the difficulty.
        - On the rise: ``d`` from -3 to 0 and ``d2`` from 0 to 2, with the lower bound at the frequency 0.

        `check_param_tuple_validity` drops the tuples whose root lies below 0, at the maximum or outside the interval,
        and those whose interval holds both points at which ``F`` takes the value ``F(m + d)``.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", 0.0, 0.0, 1.0),
                    ParamAxis("d2", -1.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=90,
                summary=(
                    "The root lies right of the maximum, up to extremely close to it, where the function is nearly "
                    "flat. The closer, the harder the test problems, except on extremely wide intervals. With a root "
                    "close to the maximum, intervals wider than those of this recipe are easier."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("d1", 0.0, 1.0, 0.05),
                    ParamAxis("d2", 0.0, 0.0, 1.0),
                ),
                n_tuples=50,
                summary=(
                    "The root lies left of the maximum and close to it, where the function is nearly flat. The "
                    "closer, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 0.0, 8.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d1", -2.0, 1.0, 0.1),
                    ParamAxis("d2", 3.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=170,
                summary=(
                    "The root lies on the fall, up to extremely far out on the flat tail. The further out the root "
                    "and the wider the interval, the harder the test problems, until the difficulty levels off. A "
                    "lower bound still further right of the maximum hardly changes the difficulty."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -3.0, 0.0, 0.1),
                    ParamAxis("d1", 1.0, 1.0, 1.0),
                    ParamAxis("d2", 0.0, 2.0, 0.1),
                ),
                n_tuples=70,
                summary=(
                    "The root lies on the rise, from close to the frequency 0 to close to the maximum. These test "
                    "problems are easy."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = PlancksLawParamConditions
        if not d1 <= 1.0:
            return ParamTupleValidity.new_invalid(conditions.D1_IS_AT_MOST_1)
        elif not _X_OF_MAXIMUM + d > 0.0:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_RIGHT_OF_0)
        elif not abs(d) >= _LOWEST_DISTANCE_FROM_MAXIMUM:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_AWAY_FROM_MAXIMUM)
        elif not (_X_OF_MAXIMUM * (1.0 - d1) < _X_OF_MAXIMUM + d and d < d2):
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        elif not _planck_function(_X_OF_MAXIMUM + d) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        elif not self._has_opposite_signs_at_bounds(d, d1, d2):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    # d = 1 - _X_OF_MAXIMUM puts the root at exactly 1, and d = 4 - _X_OF_MAXIMUM at exactly 4
    test_cases = (
        FormulaTestCase.value(params={"d": 1.0 - _X_OF_MAXIMUM, "d1": 1.0, "d2": 0.0}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"d": 1.0 - _X_OF_MAXIMUM, "d1": 1.0, "d2": 0.0}, x=1.25, c=0.25, expected=0.0),
        FormulaTestCase.value(params={"d": 1.0 - _X_OF_MAXIMUM, "d1": 1.0, "d2": 0.0}, x=0.75, c=-0.25, expected=0.0),
        # F is 0 at the frequency 0
        FormulaTestCase.value(
            params={"d": 1.0 - _X_OF_MAXIMUM, "d1": 1.0, "d2": 0.0}, x=0.0, c=0.0, expected=-1.0 / math.expm1(1.0)
        ),
        # next to the root
        FormulaTestCase.value(
            params={"d": 1.0 - _X_OF_MAXIMUM, "d1": 1.0, "d2": 0.0},
            x=1.25,
            c=0.0,
            expected=1.25**3 / math.expm1(1.25) - 1.0 / math.expm1(1.0),
        ),
        # c = 1/4 stretches x about 0 by the factor 4/5, so x = 2.5 gives u = 2
        FormulaTestCase.value(
            params={"d": 1.0 - _X_OF_MAXIMUM, "d1": 1.0, "d2": 0.0},
            x=2.5,
            c=0.25,
            expected=8.0 / math.expm1(2.0) - 1.0 / math.expm1(1.0),
        ),
        # right of the maximum; a negative c shifts x, so x = 7.75 gives u = 8
        FormulaTestCase.value(
            params={"d": 4.0 - _X_OF_MAXIMUM, "d1": 0.0, "d2": 16.0},
            x=7.75,
            c=-0.25,
            expected=512.0 / math.expm1(8.0) - 64.0 / math.expm1(4.0),
        ),
        # so far out on the tail that F is 0 in float64
        FormulaTestCase.value(
            params={"d": 4.0 - _X_OF_MAXIMUM, "d1": 0.0, "d2": 2.0**20},
            x=2.0**20,
            c=0.0,
            expected=-64.0 / math.expm1(4.0),
        ),
        FormulaTestCase.invalid(params={"d": -1.0, "d1": 1.25, "d2": 0.0}),  # the lower bound below 0
        FormulaTestCase.invalid(params={"d": -2.9, "d1": 1.0, "d2": 0.0}),  # the root below 0
        FormulaTestCase.invalid(params={"d": 0.0, "d1": 1.0, "d2": 1.0}),  # the root at the maximum
        FormulaTestCase.invalid(params={"d": 2.0**-21, "d1": 0.0, "d2": 1.0}),  # the root too close to the maximum
        FormulaTestCase.invalid(params={"d": -(2.0**-21), "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.invalid(params={"d": -1.0, "d1": 0.25, "d2": 0.0}),  # the root left of the lower bound
        FormulaTestCase.invalid(params={"d": 1.0, "d1": 0.0, "d2": 1.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"d": 720.0, "d1": 0.0, "d2": 1024.0}),  # f is too small right of the root
        FormulaTestCase.invalid(params={"d": 1.0, "d1": 1.0, "d2": 2.0}),  # the 2nd root, left of the maximum, inside
        FormulaTestCase.invalid(params={"d": -1.0, "d1": 1.0, "d2": 4.0}),  # the 2nd root, right of the maximum, inside
        FormulaTestCase.interval_bounds(
            params={"d": -1.0, "d1": 0.5, "d2": 0.5}, expected=(0.5 * _X_OF_MAXIMUM, _X_OF_MAXIMUM + 0.5)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class PlancksLawPresentation(FormulaPresentation, formula=PlancksLaw):
    """This class declares what a reader sees of `PlancksLaw`."""

    param_presentations = (
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                r"The distance from the maximum to the root, at $\c = 0$. Above 0, the root lies right of the maximum, "
                "on the fall. Below 0, the root lies left of the maximum, on the rise."
            ),
        ),
        ParamPresentation(
            "d1",
            latex_symbol="d_1",
            meaning=(
                r"The distance from the maximum to the lower bound, as a multiple of $\tmp{m}$, the maximum's distance "
                r"to 0. For $\param{d1} = 0$, the interval starts at the maximum. For $\param{d1} = 1$, it starts at "
                r"the frequency 0, where $\fn{F}$ is 0. For a negative $\param{d1}$, it starts right of the maximum."
            ),
        ),
        ParamPresentation(
            "d2",
            latex_symbol="d_2",
            meaning=(
                r"The distance from the maximum to the upper bound. Like $\param{d}$, it is measured on the x-axis "
                r"itself, not as a multiple of $\tmp{m}$."
            ),
        ),
    )
    definitions = (
        (r"\fn{F}(\x)", r"\frac{\x^3}{e^{\x} - 1}"),
        (r"\tmp{m}", r"2.8214\ldots"),
        (r"\tmp{r}", r"\tmp{m} + \param{d}"),
        (r"\tmp{u}", position_on_half_line_latex(r"\tmp{r}")),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\tmp{r})"
    interval = r"[\tmp{m} (1 - \param{d1}), \tmp{m} + \param{d2}]"
    summary = (
        "Planck's law for the light that a hot body sends out at each frequency, minus a level, with 1 root. The "
        "function rises to a maximum, and then falls along a tail that gets extremely flat."
    )
    notes = (
        r"Planck's law gives the spectrum of the light that a hot body sends out, such as the sun. $\x$ is the "
        r"frequency $\nu$ relative to the temperature $T$: $$\x = \frac{h \nu}{k T},$$ with $h$ Planck's constant and "
        r"$k$ Boltzmann's constant.",
        "The formula leaves out the law's usual factor, which is constant at a fixed temperature.",
        r"$\fn{F}$ has its maximum at $\tmp{m}$, the positive solution of $\tmp{m} = 3 (1 - e^{-\tmp{m}})$.",
        root_moves_by_c_note(r"\tmp{r}"),
        r"A frequency can't be below 0, so the formula takes $\x \ge 0$ as the domain of $\fn{F}$. Left of 0, $\fn{F}$ "
        "would be positive again.",
        shifts_or_stretches_x_note(),
        shifted_or_stretched_position_and_offsets_note(root_latex=r"\tmp{r}"),
        r"Next to the root, $f$ is computed as $$\fn{F}(\tmp{r}) \frac{A \Delta + 3 s^2 + s^3 - k (e^{\Delta} - 1 - "
        r"\Delta)}{1 + k (e^{\Delta} - 1)},$$ with $s = \frac{\Delta}{\tmp{r}}$, $k = \frac{1}{1 - e^{-\tmp{r}}}$ and "
        r"$A = \frac{3}{\tmp{r}} - k$, so 2 nearly equal values of $\fn{F}$ are never subtracted. $A$ is 0 for a root "
        r"at the maximum, so it is computed from $\param{d}$ in a form without cancellation.",
    )
    effect_of_c = ShiftsOrStretchesX()


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function stands outside the formula's class, because numba compiles no methods.
@numba.njit
def _planck_function(u: float) -> float:
    """Return ``u^3/(exp(u) - 1)``, and its limit 0 at ``u = 0``.

    The numerator and the denominator are multiplied by ``exp(-u)``, because ``exp(u)`` overflows for a large ``u``.
    """
    if u > 0.0:
        return u * u * u * math.exp(-u) / -math.expm1(-u)
    else:
        return 0.0
