"""This formula is the rectified sine wave minus a level: a sine wave whose lower half is set to 0 or flipped up."""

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
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class RectifiedSineWaveParamConditions(ParamConditionsEnum):
    """`RectifiedSineWaveParamConditions` holds the conditions on the parameters of `RectifiedSineWave`."""

    W_IS_IN_RANGE = r"$0 \le \param{w} \le 1$"
    N_IS_NON_NEGATIVE_INTEGER = r"$\param{n}$ is an integer of at least 0"
    LEVEL_LIES_BETWEEN_KINKS_AND_CRESTS = (
        r"$0 < \param{d} < 1$, so that the level lies between the kinks and the crests"
    )


class RectifiedSineWave(Formula):
    """`RectifiedSineWave` is ``max(sin(u), 0) + w*max(-sin(u), 0) - d``, with ``u = x - c``.

    A rectifier turns an alternating voltage into one that is never negative. The rectified wave is a row of humps, with
    a kink wherever the sine crosses 0.

    - ``w`` is the weight of the flipped lower half of each wave, from 0 to 1:

      - ``w = 0`` sets the lower half to 0, which is called the half-wave form;
      - ``w = 1`` flips the lower half up, which gives ``abs(sin(u))`` and is called the full-wave form.
    - ``n`` is the number of full waves in the interval beyond the hump right of 0, a whole number of at least 0.
    - ``d`` is the level, between 0 and 1. Without a level, the half-wave form would be exactly 0 between its humps.

    The interval is ``[-pi, 2*pi*n + pi/2]``: it starts at the kink half a wave before the hump right of 0, and ends on
    the crest of the last hump.

    The level crosses the last hump once and every other hump twice, so the half-wave form has ``2*n + 1`` roots and the
    full-wave form ``4*n + 3``.

    ``c`` shifts x, so every root moves by ``c``.
    """

    number = (2, 12, 6)
    name = "Rectified sine wave"
    stable_id = "dzdsnliu"
    param_names = ("w", "n", "d")
    param_conditions = (RectifiedSineWaveParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, w: float, n: float, d: float) -> float:
        """Evaluate ``sin(u) - d`` on the upper half of each wave, and ``-w*sin(u) - d`` on the lower half."""
        sine = math.sin(x - c)
        if sine >= 0.0:
            return sine - d
        else:
            return -w * sine - d

    def interval_bounds(self, w: float, n: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-pi, 2*pi*n + pi/2]``."""
        return (-math.pi, 2.0 * math.pi * n + 0.5 * math.pi)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: next to 1 kink, the hump right of 0, many humps, and next to many kinks.

        - Next to 1 kink: the half-wave form at ``n = 0``, with ``d`` from 2^-25 to 2^-5.
        - The hump right of 0: both forms at ``n = 0``, with ``d`` from 0.05 to 0.95.
        - Many humps: both forms, with ``n`` from 1 to 2^30 and ``d`` from 0.05 to 0.95.
        - Next to many kinks: the half-wave form, with ``n`` from 1 to 2^20 and ``d`` from 2^-20 to 2^-5.

        The full-wave form has no recipe next to its kinks: 2 of its roots lie extremely close together there, so
        the range of ``c`` would be too small for a valid test problem.
        """
        both_forms_axis = ParamAxis("w", 0.0, 1.0, 1.0)
        half_wave_form_axis = ParamAxis("w", 0.0, 0.0, 1.0)
        no_further_wave_axis = ParamAxis("n", 0.0, 0.0, 1.0)
        return (
            ParamProductGrid(
                axes=(half_wave_form_axis, no_further_wave_axis, ParamAxis("d", -25.0, -5.0, 0.25, ParamNotation.POW2)),
                summary=(
                    "The function is flat up to a kink, and the root lies just right of that kink. The closer to the "
                    "kink, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(both_forms_axis, no_further_wave_axis, ParamAxis("d", 0.05, 0.95, 0.05)),
                summary="The interval holds the hump right of 0 and, in the full-wave form, the hump left of it.",
            ),
            ParamSubsetGrid(
                axes=(
                    both_forms_axis,
                    ParamAxis("n", 0.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", 0.05, 0.95, 0.05),
                ),
                n_tuples=250,
                summary="The interval holds from a few humps to billions, and the level crosses each of them.",
            ),
            ParamSubsetGrid(
                axes=(
                    half_wave_form_axis,
                    ParamAxis("n", 0.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -20.0, -5.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The function is flat between its humps, and the roots lie extremely close to the kinks at both "
                    "ends of each hump."
                ),
            ),
        )

    def check_param_tuple_validity(self, w: float, n: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = RectifiedSineWaveParamConditions
        if not 0.0 <= w <= 1.0:
            return ParamTupleValidity.new_invalid(conditions.W_IS_IN_RANGE)
        elif not (n >= 0.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_NON_NEGATIVE_INTEGER)
        elif not 0.0 < d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.LEVEL_LIES_BETWEEN_KINKS_AND_CRESTS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"w": 0.5, "n": 1.0, "d": 0.25}, x=0.5 * math.pi, c=0.0, expected=0.75),  # a crest
        FormulaTestCase.value(
            params={"w": 0.5, "n": 1.0, "d": 0.25}, x=1.5 * math.pi, c=0.0, expected=0.25
        ),  # the crest of a flipped hump
        FormulaTestCase.value(params={"w": 0.5, "n": 1.0, "d": 0.25}, x=0.0, c=0.0, expected=-0.25),  # a kink
        FormulaTestCase.value(params={"w": 0.0, "n": 1.0, "d": 0.25}, x=4.0, c=0.0, expected=-0.25),  # the flat part
        FormulaTestCase.value(params={"w": 1.0, "n": 0.0, "d": 0.5}, x=math.pi / 6.0, c=0.0, expected=0.0),  # a root
        FormulaTestCase.value(
            params={"w": 1.0, "n": 0.0, "d": 0.5}, x=0.25 + math.pi / 6.0, c=0.25, expected=0.0
        ),  # c moves the root
        FormulaTestCase.invalid(params={"w": -0.5, "n": 1.0, "d": 0.25}),
        FormulaTestCase.invalid(params={"w": 1.5, "n": 1.0, "d": 0.25}),
        FormulaTestCase.invalid(params={"w": 0.5, "n": -1.0, "d": 0.25}),
        FormulaTestCase.invalid(params={"w": 0.5, "n": 1.5, "d": 0.25}),
        FormulaTestCase.invalid(params={"w": 0.5, "n": 1.0, "d": 0.0}),  # the level of the flat part at w = 0
        FormulaTestCase.invalid(params={"w": 0.5, "n": 1.0, "d": 1.0}),  # the level of the crests
        FormulaTestCase.interval_bounds(params={"w": 0.5, "n": 1.0, "d": 0.25}, expected=(-math.pi, 2.5 * math.pi)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RectifiedSineWavePresentation(FormulaPresentation, formula=RectifiedSineWave):
    """This class declares what a reader sees of `RectifiedSineWave`."""

    param_presentations = (
        ParamPresentation(
            "w",
            latex_symbol="w",
            meaning="The weight of the flipped half of each wave: 0 for the half-wave form, 1 for the full-wave form.",
        ),
        ParamPresentation("n", latex_symbol="n", meaning="The number of full waves beyond the hump right of 0."),
        ParamPresentation("d", latex_symbol="d", meaning="The level."),
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"\max(\sin(\x), 0) + \param{w} \max(-\sin(\x), 0)",
        ),
    )
    expression = r"\fn{F}(\x - \c) - \param{d}"
    interval = r"\left[-\pi, 2 \pi \param{n} + \frac{\pi}{2}\right]"
    summary = (
        "A sine wave whose lower half is set to 0 or flipped up, minus a level. The function is a row of humps with a "
        "kink wherever the sine crosses 0, and the level crosses every hump."
    )
    notes = (
        r"A rectifier turns an alternating voltage into one that is never negative. The half-wave form sets the lower "
        r"half of each wave to 0, and the full-wave form, the absolute value of the sine, flips it up.",
        r"The recipes hold only these 2 forms, because a wave with $\param{w}$ between 0 and 1 has no name of its own.",
        r"The half-wave form has $2 \param{n} + 1$ roots, and the full-wave form $4 \param{n} + 3$.",
        every_root_moves_by_c_note(),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
