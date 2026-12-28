"""This formula is a damped oscillation minus a level, ``exp(-zeta*u)*cos(u) - d`` with ``u = x - c``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES

# The waves fade by at most 10 to this power over the interval. The limit is half of
# `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`, so that neither the waves' amplitude nor the product
# of 2 amplitudes underflows.
_MAX_N_DECADES_OF_DECAY = HIGHEST_N_DECADES_OF_FUNCTION_VALUES / 2.0


class DampedOscillationParamConditions(ParamConditionsEnum):
    """`DampedOscillationParamConditions` holds the conditions on the parameters of `DampedOscillation`."""

    ZETA_D_AND_B_ARE_IN_RANGE = r"$\param{zeta} > 0$, $\param{d} < 1$ and $\param{b} > 0$"
    FUNCTION_IS_NEGATIVE_AT_UPPER_BOUND = (
        r"$f(\param{b}, 0) < 0$, so that $f$ has opposite signs at the 2 bounds at $\c = 0$"
    )
    WAVES_DO_NOT_FADE_TOO_FAR = (
        r"$\param{zeta} \param{b} \le 150 \ln(10)$, so that the waves fade by no more than a factor of $10^{150}$, and "
        r"a solver that multiplies or divides 2 function values stays within the range of floating-point numbers"
    )


class DampedOscillation(Formula):
    """`DampedOscillation` is ``exp(-zeta*u)*cos(u) - d`` with ``u = x - c``, on the interval ``[0, b]``.

    It is a cosine wave whose amplitude decays exponentially, as in the free vibration of a damped mass on a spring.

    - ``zeta`` is the damping, a positive number: the rate of decay relative to the angular frequency 1 of the wave. A
      small ``zeta`` is approximately equal to the damping ratio of the vibration.
    - ``d`` is the level, below 1, so that f is positive at the lower bound at ``c = 0``. At ``d = 0``, every wave
      crosses the level, at the zeros of the cosine; above 0, only the first waves are high enough to cross it.
    - ``b`` is the upper bound of the interval. A tuple is valid only when f is negative there at ``c = 0``, and when
      the waves fade by no more than a factor of 10^150 over the interval.

    ``c`` shifts x, so the roots at ``c = 0`` move by ``c``.
    """

    number = (2, 13, 4)
    name = "Damped oscillation"
    stable_id = "ukz4ddcp"
    param_names = ("zeta", "d", "b")
    param_conditions = (DampedOscillationParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, zeta: float, d: float, b: float) -> float:
        """Evaluate ``exp(-zeta*u)*cos(u) - d`` at ``u = x - c``."""
        u = x - c
        return math.exp(-zeta * u) * math.cos(u) - d

    def interval_bounds(self, zeta: float, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: the zeros of the wave, and a level above 0.

        `check_param_tuple_validity` rejects a large part of the tuples: those with f positive at the upper bound, and
        those whose waves fade too far.

        - The zeros: 330 pairs of ``zeta`` from 2^-20 to 1 and ``b`` from 2 to 2^30, at ``d = 0``. ``b`` grows
          in small steps, factors of 2^0.1, so that enough pairs remain: about half of the pairs are invalid, because
          the cosine is positive at ``b``.
        - A level above 0: 200 triples of ``zeta`` from 2^-10 to 1, ``d`` from 0.05 to 0.95 and ``b`` from 4 to 2^20.
          From about ``b = 2^18.4`` on, the waves fade too far at every ``zeta``, so a larger ``b`` would add no valid
          triple.

        No recipe takes a level below 0. It is valid, but f is then a shifted and scaled copy of f at a level above 0:
        with ``u = v + pi``, f equals ``-exp(-zeta*pi)*(exp(-zeta*v)*cos(v) - d2)``, where the level
        ``d2 = -d*exp(zeta*pi)`` lies above 0.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("zeta", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("b", 1.0, 30.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=330,
                summary=(
                    "The level is 0, so every wave crosses it, and the widest intervals hold many millions of waves. "
                    "The waves may fade by many orders of magnitude."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("zeta", -10.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", 0.05, 0.95, 0.05),
                    ParamAxis("b", 2.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=200,
                summary=(
                    "The level lies above 0, so only the first waves cross it. The wider the interval, the harder the "
                    "test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, zeta: float, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DampedOscillationParamConditions
        if not (zeta > 0.0 and d < 1.0 and b > 0.0):
            return ParamTupleValidity.new_invalid(conditions.ZETA_D_AND_B_ARE_IN_RANGE)
        elif not zeta * b <= _MAX_N_DECADES_OF_DECAY * math.log(10.0):
            return ParamTupleValidity.new_invalid(conditions.WAVES_DO_NOT_FADE_TOO_FAR)
        elif not self.parametrized_fun(b, 0.0, zeta, d, b) < 0.0:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NEGATIVE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"zeta": 0.5, "d": 0.25, "b": 4.0}, x=0.0, c=0.0, expected=0.75),
        FormulaTestCase.value(params={"zeta": 0.5, "d": 0.0, "b": 4.0}, x=0.5 * math.pi, c=0.0, expected=0.0),  # a root
        FormulaTestCase.value(
            params={"zeta": 0.5, "d": 0.25, "b": 4.0}, x=math.pi, c=0.0, expected=-math.exp(-0.5 * math.pi) - 0.25
        ),  # half a period after x = 0
        FormulaTestCase.value(
            params={"zeta": 0.5, "d": 0.25, "b": 4.0}, x=0.0, c=math.pi, expected=-math.exp(0.5 * math.pi) - 0.25
        ),  # c shifts the function
        FormulaTestCase.invalid(params={"zeta": 0.0, "d": 0.25, "b": 4.0}),
        FormulaTestCase.invalid(params={"zeta": 0.5, "d": 1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"zeta": 0.5, "d": 0.25, "b": 0.0}),
        FormulaTestCase.invalid(params={"zeta": 0.5, "d": 0.0, "b": 1.0}),  # before the first root
        # f is negative at the upper bound, but the waves fade by a factor of 10^150.9
        FormulaTestCase.invalid(params={"zeta": 0.5, "d": 0.0, "b": 695.0}),
        FormulaTestCase.interval_bounds(params={"zeta": 0.5, "d": 0.25, "b": 4.0}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DampedOscillationPresentation(FormulaPresentation, formula=DampedOscillation):
    """This class declares what a reader sees of `DampedOscillation`."""

    param_presentations = (
        ParamPresentation("zeta", latex_symbol=r"\zeta", meaning="The damping: how fast the waves fade."),
        ParamPresentation("d", latex_symbol="d", meaning="The level."),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{-\param{zeta} \tmp{u}} \cos(\tmp{u}) - \param{d}"
    interval = r"[0, \param{b}]"
    summary = (
        "A cosine wave whose amplitude decays exponentially, minus a level. At the level 0, it has a root at every "
        "zero of the cosine; at a level above 0, it has roots only on the first waves."
    )
    notes = (
        r"For a small $\param{zeta}$, the damping is approximately equal to the damping ratio of a vibration. The wave "
        r"has the angular frequency 1, so the interval holds about $\frac{\param{b}}{2 \pi}$ waves.",
        r"The recipes hold no level below 0, because $f$ is then a shifted and scaled copy of $f$ at a level above 0: "
        r"with $\tmp{u} = v + \pi$, $f$ equals "
        r"$-e^{-\param{zeta} \pi} \left(e^{-\param{zeta} v} \cos(v) - d_2\right)$, where the level "
        r"$d_2 = -\param{d} e^{\param{zeta} \pi}$ lies above 0.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
