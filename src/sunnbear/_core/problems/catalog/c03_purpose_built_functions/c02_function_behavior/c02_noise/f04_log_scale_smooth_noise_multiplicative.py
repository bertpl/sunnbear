"""This formula is the line ``u = x - c`` times a positive factor of smooth noise that looks alike at every scale."""

import math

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
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    HIGHEST_LOG_SCALE_SMOOTH_NOISE_FREQUENCY,
    centered_uniform_noise,
    log_scale_smooth_noise,
)


class LogScaleSmoothNoiseMultiplicativeParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `LogScaleSmoothNoiseMultiplicative`."""

    W_IS_POSITIVE = r"$\param{w} > 0$"
    FUNCTION_VALUES_ARE_WITHIN_LIMIT = (
        r"$|f| \le 2 e^{\param{w}} \le 10^{150}$, so that $f$ stays far from overflow for every $\c$ of the benchmark"
    )
    S_IS_IN_RANGE = r"$0 < \param{s} \le 10^9$, the largest frequency of the log-scale smooth noise"


class LogScaleSmoothNoiseMultiplicative(Formula):
    """`LogScaleSmoothNoiseMultiplicative` is ``u*exp(w*L(u, s))`` with ``u = x - c``, on ``[-1, 1]``.

    ``L`` is `log_scale_smooth_noise`: smooth noise within [-1, 1] that goes through ``s`` new noise values each time
    ``abs(u)`` halves, and is the same on both sides of ``u = 0``.

    The factor ``exp(w*L(u, s))`` is always positive, so f changes sign only at its root ``x = c``, where f is 0
    because the line is.

    ``w`` is the strength of the noise:

    - at a small ``w``, the factor is about ``1 + w*L(u, s)``, so f is close to the line;
    - at a large ``w``, the factor spans many orders of magnitude, so ``abs(f)`` says little about how far x is from
      the root.

    ``s`` is the frequency of the noise. As x approaches the root, ``abs(f)`` falls faster than ``abs(u)`` where the
    noise falls, and more slowly where the noise rises; from ``w*s = ln(2)/3``, about 0.23, on, ``abs(f)`` can even
    rise where the noise rises, because there the noise's steepest rise, 3 per unit of its argument
    ``s*log2(abs(u))``, outweighs the line's fall.

    `LogPeriodicSwings` has the same form with a cosine in the place of the noise, so its factor repeats exactly from
    scale to scale, while this factor never repeats.

    ``c`` shifts x, so the root lies at ``x = c``, and the noise moves with it.
    """

    number = (3, 2, 2, 4)
    name = "Log-scale smooth noise - multiplicative"
    stable_id = "j66ctlpm"
    param_names = ("w", "s")
    param_conditions = (LogScaleSmoothNoiseMultiplicativeParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, w: float, s: float) -> float:
        """Evaluate the line times its factor of noise; the noise is 0 at ``u = 0``, where the line makes f 0."""
        u = x - c
        return u * math.exp(w * log_scale_smooth_noise(u, s))

    def interval_bounds(self, w: float, s: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 for weak noise, which gives the easiest test problems, and 1 for stronger noise.

        - The recipes meet at ``w = 10^-2``: below it, ``w`` changes the difficulty slowly, and above it fast, so the
          recipe for stronger noise has more tuples per decade of ``w``.
        - ``w`` starts where candidate validation rejects some of the test problems as linear; at a small ``s``,
          validation still rejects some of them at a larger ``w``. ``w`` stops at 10^2, because at a larger ``w`` the
          test problems hardly get harder.
        - ``s`` stops at 10^2, because above about ``s = 10`` it hardly changes the test problems.
        """
        s_axis = ParamAxis("s", -1.0, 2.0, 0.1, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(ParamAxis("w", -10.0, -2.0, 0.1, ParamNotation.POW10), s_axis),
                n_tuples=120,
                summary=(
                    "Barely any to weak noise, which leaves the function nearly a straight line. These are the easiest "
                    "test problems of this formula."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("w", -2.0, 2.0, 0.1, ParamNotation.POW10), s_axis),
                n_tuples=300,
                summary=(
                    "Weak to extremely strong noise. The difficulty rises steeply with the noise, until it levels off "
                    "at the strongest noise."
                ),
            ),
        )

    def check_param_tuple_validity(self, w: float, s: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogScaleSmoothNoiseMultiplicativeParamConditions
        if not w > 0.0:
            return ParamTupleValidity.new_invalid(conditions.W_IS_POSITIVE)
        elif not 0.0 < s <= HIGHEST_LOG_SCALE_SMOOTH_NOISE_FREQUENCY:
            return ParamTupleValidity.new_invalid(conditions.S_IS_IN_RANGE)

        # ``abs(f)`` is largest inside the interval, where the search for the c-range does not check it. The exponent
        # is capped so that the power does not overflow; at the cap, the power already exceeds the limit.
        if not 2.0 * math.exp(min(w, 700.0)) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_WITHIN_LIMIT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # At abs(u) = 1, the noise is the noise value of the integer 0, at every s.
        FormulaTestCase.value(
            params={"w": 2.0, "s": 3.0}, x=1.0, c=0.0, expected=math.exp(2.0 * centered_uniform_noise(0.0))
        ),
        FormulaTestCase.value(
            params={"w": 2.0, "s": 3.0}, x=-1.0, c=0.0, expected=-math.exp(2.0 * centered_uniform_noise(0.0))
        ),
        # At u = 1/2 and s = 2, the noise is the noise value of the integer -2.
        FormulaTestCase.value(
            params={"w": 2.0, "s": 2.0}, x=0.5, c=0.0, expected=0.5 * math.exp(2.0 * centered_uniform_noise(-2.0))
        ),
        FormulaTestCase.value(params={"w": 2.0, "s": 2.0}, x=0.25, c=0.25, expected=0.0),  # x is the root
        FormulaTestCase.value(
            params={"w": 2.0, "s": 2.0}, x=0.25, c=-0.25, expected=0.5 * math.exp(2.0 * centered_uniform_noise(-2.0))
        ),  # c moves the root and the noise
        FormulaTestCase.invalid(params={"w": 0.0, "s": 1.0}),
        FormulaTestCase.invalid(params={"w": 400.0, "s": 1.0}),
        FormulaTestCase.invalid(params={"w": 2.0, "s": 0.0}),
        FormulaTestCase.invalid(params={"w": 2.0, "s": 2e9}),
        FormulaTestCase.interval_bounds(params={"w": 2.0, "s": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogScaleSmoothNoiseMultiplicativePresentation(FormulaPresentation, formula=LogScaleSmoothNoiseMultiplicative):
    """This class declares what a reader sees of `LogScaleSmoothNoiseMultiplicative`."""

    param_presentations = (
        ParamPresentation(
            "w",
            latex_symbol="w",
            meaning=r"The strength of the noise: the factor lies within $e^{-\param{w}}$ and $e^{\param{w}}$.",
        ),
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=r"The frequency of the noise: the number of new noise values each time $|\x - \c|$ halves.",
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u} \exp\left(\param{w} \logscalesmoothnoise{\tmp{u}}{\param{s}}\right)"
    interval = "[-1, 1]"
    summary = (
        "A straight line times a positive factor of smooth noise, which goes up and down as x approaches the root and "
        "looks alike at every scale."
    )
    notes = (
        r"The factor is always positive, so $f$ changes sign only at its root $\x = \c$.",
        r"As $\x$ approaches the root, $|f|$ falls faster than $|\tmp{u}|$ where the noise falls, and more slowly "
        r"where the noise rises. From about $\param{w} \param{s} = 0.23$ on, $|f|$ can even rise where the noise "
        "rises.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
