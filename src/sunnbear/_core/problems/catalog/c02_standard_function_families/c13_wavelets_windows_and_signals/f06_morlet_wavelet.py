"""This formula is the Morlet wavelet minus a level, ``cos(omega*u)*exp(-u^2/2) - d`` with ``u = x - c``."""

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
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS


class MorletWaveletParamConditions(ParamConditionsEnum):
    """`MorletWaveletParamConditions` holds the conditions on the parameters of `MorletWavelet`."""

    OMEGA_D_AND_B_ARE_IN_RANGE = r"$\param{omega} > 0$, $\param{d} < 1$ and $\param{b} > 0$"
    FUNCTION_IS_NEGATIVE_AT_UPPER_BOUND = (
        r"$f(\param{b}, 0) < 0$, so that $f$ has opposite signs at the 2 bounds at $\c = 0$"
    )
    AT_LEVEL_0_FUNCTION_IS_NONZERO_ON_TAIL = (
        r"for $\param{d} = 0$, $e^{-\param{b}^2/2} \ge 2^{-1000}$, so that the waves do not underflow to 0"
    )


class MorletWavelet(Formula):
    """`MorletWavelet` is ``cos(omega*u)*exp(-u^2/2) - d`` with ``u = x - c``, on the interval ``[0, b]``.

    The Morlet wavelet is a wave that fades out on both sides under a bell curve. It takes complex values, and the
    formula is its real part.

    The complex wave has a small constant subtracted, so that the wavelet's integral is 0. The formula leaves out that
    constant, ``exp(-omega^2/2)``, which is below 10^-5 at each ``omega`` of the recipes.

    - ``omega`` is the frequency of the wave, above 0: the higher it is, the more waves fit under the bell curve.
    - ``d`` is the level, below 1, so that f is positive at the lower bound at ``c = 0``. At ``d = 0``, every wave
      crosses the level, at the zeros of the cosine; above 0, only the highest waves cross it.
    - ``b`` is the upper bound of the interval. A tuple is valid only when f is negative there at ``c = 0``.

      At ``d = 0``, the waves' height ``exp(-b^2/2)`` is also at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS` there, so
      that the waves do not underflow to 0. This condition allows ``b`` up to about 37.

    ``c`` shifts x, so every root moves by ``c``.

    References:
        - Grossmann, A., & Morlet, J. (1984). Decomposition of Hardy functions into square integrable wavelets of
          constant shape. SIAM Journal on Mathematical Analysis 15(4), 723-736. https://doi.org/10.1137/0515056
    """

    number = (2, 13, 6)
    name = "Morlet wavelet"
    stable_id = "octjtkw9"
    param_names = ("omega", "d", "b")
    param_conditions = (MorletWaveletParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, omega: float, d: float, b: float) -> float:
        """Evaluate ``cos(omega*u)*exp(-u^2/2) - d`` at ``u = x - c``."""
        u = x - c
        return math.cos(omega * u) * math.exp(-0.5 * u * u) - d

    def interval_bounds(self, omega: float, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: the zeros of the wave, and a level above 0.

        - The zeros: ``omega`` from 5 to 40 and ``b`` from 0.5 to 37, at ``d = 0``. `check_param_tuple_validity` rejects
          the tuples whose cosine is positive at ``b``. At a larger ``b``, the waves would underflow to 0.
        - A level above 0: ``omega`` from 5 to 50, ``d`` from 0.05 to 0.95 and ``b`` from 2 to 2^30, where the
          difficulty peaks.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("omega", 5.0, 40.0, 1.0),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("b", 0.5, 37.0, 0.5),
                ),
                n_tuples=350,
                summary=(
                    "The level is 0, so every wave crosses it, and the waves may fade by many orders of magnitude. The "
                    "further they fade, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("omega", 5.0, 50.0, 1.0),
                    ParamAxis("d", 0.05, 0.95, 0.05),
                    ParamAxis("b", 1.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=190,
                summary=(
                    "The level lies above 0, so only the highest waves cross it, and the rest of the interval is "
                    "nearly flat. The lower the level, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, omega: float, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = MorletWaveletParamConditions
        if not (omega > 0.0 and d < 1.0 and b > 0.0):
            return ParamTupleValidity.new_invalid(conditions.OMEGA_D_AND_B_ARE_IN_RANGE)
        elif d == 0.0 and not math.exp(-0.5 * b * b) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.AT_LEVEL_0_FUNCTION_IS_NONZERO_ON_TAIL)
        elif not self._has_opposite_signs_at_bounds(omega, d, b):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NEGATIVE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"omega": 5.0, "d": 0.25, "b": 2.0}, x=0.0, c=0.0, expected=0.75),  # the top
        FormulaTestCase.value(
            params={"omega": 5.0, "d": 0.0, "b": 0.5}, x=0.1 * math.pi, c=0.0, expected=0.0
        ),  # a root
        FormulaTestCase.value(
            params={"omega": 5.0, "d": 0.25, "b": 2.0},
            x=0.2 * math.pi,
            c=0.0,
            expected=-math.exp(-0.02 * math.pi**2) - 0.25,
        ),  # half a period after x = 0
        FormulaTestCase.value(
            params={"omega": 5.0, "d": 0.25, "b": 2.0},
            x=0.0,
            c=0.2 * math.pi,
            expected=-math.exp(-0.02 * math.pi**2) - 0.25,
        ),  # c shifts the function
        FormulaTestCase.invalid(params={"omega": 0.0, "d": 0.25, "b": 2.0}),
        FormulaTestCase.invalid(params={"omega": 5.0, "d": 1.0, "b": 2.0}),  # the level at the highest crest
        FormulaTestCase.invalid(params={"omega": 5.0, "d": 0.25, "b": 0.0}),
        FormulaTestCase.invalid(params={"omega": 5.0, "d": 0.0, "b": 0.25}),  # before the first root
        FormulaTestCase.invalid(params={"omega": math.pi, "d": 0.0, "b": 39.0}),  # the waves at b are too low
        FormulaTestCase.interval_bounds(params={"omega": 5.0, "d": 0.25, "b": 2.0}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class MorletWaveletPresentation(FormulaPresentation, formula=MorletWavelet):
    """This class declares what a reader sees of `MorletWavelet`."""

    param_presentations = (
        ParamPresentation(
            "omega",
            latex_symbol=r"\omega",
            meaning="The frequency of the wave: how many waves fit under the bell curve.",
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The level. At 0, every wave crosses it."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\fn{F}(\x)", r"\cos(\param{omega} \x) e^{-\x^2/2}"),)
    expression = r"\fn{F}(\x - \c) - \param{d}"
    interval = r"[0, \param{b}]"
    summary = (
        "A cosine wave that fades out under a bell curve, minus a level. At the level 0, the function has a root at "
        "every zero of the cosine; at a level above 0, it has roots only on the highest waves."
    )
    notes = (
        r"The Morlet wavelet is used to find the frequencies in a signal. It is usually written as $$\left(e^{i "
        r"\param{omega} \x} - e^{-\param{omega}^2/2}\right) e^{-\x^2/2},$$ times a constant. The formula is the real "
        r"part of that product, without the constant and without the term $e^{-\param{omega}^2/2}$, which is below "
        r"$10^{-5}$ for $\param{omega} \ge 5$.",
        every_root_moves_by_c_note(),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
