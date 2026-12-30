"""This formula is the Ricker wavelet minus a level, ``(1 - u^2)*exp(-u^2/2) - d`` with ``u = x - c``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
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
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS


class RickerWaveletParamConditions(ParamConditionsEnum):
    """`RickerWaveletParamConditions` holds the conditions on the parameters of `RickerWavelet`."""

    A_IS_BELOW_B = r"$\param{a} < \param{b}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at $\param{a}$ and $\param{b}$, for $\c = 0$"
    AT_LEVEL_0_FUNCTION_IS_NONZERO_ON_TAIL = (
        r"for $\param{d} = 0$, $|f| \ge 2^{-1000}$ at the upper bound, so that the wavelet does not underflow to 0 on "
        "the tail"
    )


class RickerWavelet(Formula):
    """`RickerWavelet` is ``W(x - c) - d`` on ``[a, b]``, with the Ricker wavelet ``W(u) = (1 - u^2)*exp(-u^2/2)``.

    The wavelet, also called the Mexican hat, is the 2nd derivative of the bell curve ``exp(-u^2/2)`` with its sign
    changed.

    The wavelet is a hump of height 1 at 0 between 2 dips, which reach down to ``-2*exp(-3/2)``, about -0.446, at
    ``-sqrt(3)`` and ``sqrt(3)``. Its roots are -1 and 1. Outside the dips, it soon gets extremely flat, close to 0.

    - ``d`` is the level. At ``d = 0``, the root of f is a root of the wavelet itself.
    - ``a`` and ``b`` are the bounds of the interval. A tuple is valid only when f has opposite signs there.

      At ``d = 0``, ``abs(f)`` is also at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS` at ``b``, so that the wavelet does
      not underflow to 0 on the tail. This condition allows ``b`` up to about 37.

    ``c`` shifts x, so every root moves by ``c``.

    References:
        - Ricker, N. (1953). The form and laws of propagation of seismic wavelets. Geophysics 18(1), 10-40.
          https://doi.org/10.1190/1.1437843
    """

    number = (2, 13, 5)
    name = "Ricker wavelet"
    stable_id = "d6ioyamm"
    param_names = ("d", "a", "b")
    param_conditions = (RickerWaveletParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, a: float, b: float) -> float:
        """Evaluate ``W(u) - d`` at ``u = x - c``, with ``1 - u^2`` as ``(1 - u)*(1 + u)``, which does not cancel."""
        u = x - c
        return (1.0 - u) * (1.0 + u) * math.exp(-0.5 * u * u) - d

    def interval_bounds(self, d: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: the wavelet's root at 1, a level on the hump, a level just above 0, and a level below 0.

        - The wavelet's root at 1: ``d = 0``, with ``a`` from 0 to 0.8 and ``b`` from 2 to 26. A larger
          ``b`` hardly changes the difficulty.
        - On the hump: ``d`` from 0.05 to 0.95, with ``a = 0`` and ``b`` from 2 to 2^30.
        - Just above 0: ``d`` from 2^-40 to 2^-5, with ``a = 0`` and ``b`` from 4 to 2^30.
        - A level below 0, on the rise after the dip: ``d`` from -1/4 to -2^-40, with ``a = 1.75``, next to the bottom
          of the dip, and ``b`` from 4 to 2^30. A tuple is valid only when the wavelet lies above the level at ``b``.

        In the last 3 recipes, ``b`` stops at 2^30, where the difficulty peaks.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", 0.0, 0.0, 1.0), ParamAxis("a", 0.0, 0.8, 0.4), ParamAxis("b", 2.0, 26.0, 1.0)),
                summary=(
                    "The level is 0, so the root is the wavelet's own root at 1. The further the interval reaches into "
                    "the extremely flat tail, the harder the test problems, until the difficulty levels off."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", 0.05, 0.95, 0.05),
                    ParamAxis("a", 0.0, 0.0, 1.0),
                    ParamAxis("b", 1.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The level crosses the hump, and the rest of the interval is a dip and a flat tail. The lower the "
                    "level, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", -40.0, -5.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", 0.0, 0.0, 1.0),
                    ParamAxis("b", 2.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=140,
                summary=(
                    "The level lies just above 0, so the root lies next to the wavelet's own root at 1, and the tail "
                    "comes extremely close to the level."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", -40.0, -2.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("a", 1.75, 1.75, 1.0),
                    ParamAxis("b", 2.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The interval starts at the bottom of the dip, and the root lies on the rise after it. The level "
                    "lies below 0, in some test problems extremely close to it."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = RickerWaveletParamConditions
        if not a < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_BELOW_B)
        elif d == 0.0 and not abs(self.parametrized_fun(b, 0.0, d, a, b)) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.AT_LEVEL_0_FUNCTION_IS_NONZERO_ON_TAIL)
        elif not self._has_opposite_signs_at_bounds(d, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.25, "a": 0.0, "b": 4.0}, x=0.0, c=0.0, expected=0.75),  # the hump's top
        FormulaTestCase.value(params={"d": 0.0, "a": 0.0, "b": 4.0}, x=1.0, c=0.0, expected=0.0),  # the wavelet's root
        FormulaTestCase.value(
            params={"d": 0.25, "a": 0.0, "b": 4.0}, x=math.sqrt(3.0), c=0.0, expected=-2.0 * math.exp(-1.5) - 0.25
        ),  # the bottom of the dip
        FormulaTestCase.value(
            params={"d": 0.0, "a": 0.0, "b": 4.0}, x=0.0, c=2.0, expected=-3.0 * math.exp(-2.0)
        ),  # c shifts the function
        FormulaTestCase.invalid(params={"d": 0.25, "a": 4.0, "b": 0.0}),  # a above b
        FormulaTestCase.invalid(params={"d": 0.0, "a": 0.0, "b": 38.0}),  # the wavelet at b is too small
        FormulaTestCase.invalid(params={"d": 0.25, "a": -4.0, "b": 4.0}),  # below the level at both bounds
        FormulaTestCase.invalid(params={"d": -0.5, "a": 0.0, "b": 4.0}),  # a level below the dips
        FormulaTestCase.interval_bounds(params={"d": 0.25, "a": 0.0, "b": 4.0}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RickerWaveletPresentation(FormulaPresentation, formula=RickerWavelet):
    """This class declares what a reader sees of `RickerWavelet`."""

    param_presentations = (
        ParamPresentation(
            "d", latex_symbol="d", meaning="The level. At 0, the root of the function is a root of the wavelet itself."
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\fn{F}(\x)", r"(1 - \x^2) e^{-\x^2/2}"),)
    expression = r"\fn{F}(\x - \c) - \param{d}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Ricker wavelet, also called the Mexican hat, minus a level: a hump between 2 dips. Outside the dips, the "
        "function soon gets extremely flat."
    )
    notes = (
        r"The wavelet is used to analyze seismic signals. It is $-1$ times the 2nd derivative of the bell curve "
        r"$e^{-\x^2/2}$, often multiplied by a constant that the formula leaves out.",
        every_root_moves_by_c_note(),
        r"$1 - \x^2$ is computed as $(1 - \x)(1 + \x)$, so that the function keeps full precision next to the "
        r"wavelet's own roots, $-1$ and 1.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
