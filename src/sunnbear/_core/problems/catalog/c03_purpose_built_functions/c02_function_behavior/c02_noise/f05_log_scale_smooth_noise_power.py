"""This formula is the signed power of ``u = x - c``; its power follows smooth noise that looks alike at every scale."""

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
    HIGHEST_LOG_SCALE_SMOOTH_NOISE_FREQUENCY,
    centered_uniform_noise,
    log_scale_smooth_noise,
    signed_power,
)

# The power ``exp(w*L(u, s))`` lies within ``exp(-w)`` and ``exp(w)``. From about ``w = 3.5`` on, the largest powers
# make f underflow to 0 at x-values away from the root, which a solver would take for roots.
_HIGHEST_W = 3.0


class LogScaleSmoothNoisePowerParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `LogScaleSmoothNoisePower`."""

    W_IS_IN_RANGE = r"$0 < \param{w} \le 3$, so that $f$ does not underflow to 0 away from the root"
    S_IS_IN_RANGE = r"$0 < \param{s} \le 10^9$, the largest frequency of the log-scale smooth noise"


class LogScaleSmoothNoisePower(Formula):
    """`LogScaleSmoothNoisePower` is ``signed_power(u, exp(w*L(u, s)))`` with ``u = x - c``, on ``[-1, 1]``.

    ``L`` is `log_scale_smooth_noise`: smooth noise within [-1, 1] that goes through ``s`` new noise values each time
    ``abs(u)`` halves, and is the same on both sides of ``u = 0``.

    The power is positive, and the signed power keeps the sign of ``u``, so f changes sign only at its root ``x = c``.
    As x approaches the root, the power goes up and down: where it is above 1, the root looks flat at that scale, and
    where it is below 1, the root looks steep.

    ``w`` is the strength of the noise: the power lies within ``exp(-w)`` and ``exp(w)``, so at a small ``w`` f is
    close to the line. ``s`` is the frequency of the noise: how often the power changes between 2 values of
    ``abs(u)``.

    `LogScaleSmoothNoiseMultiplicative` puts the same noise in a factor of the line. Its factor stays within
    ``exp(-w)`` and ``exp(w)``, while the ratio of this formula to the line, ``abs(u)**(p - 1)`` with ``p`` the power,
    has no bound as ``abs(u)`` shrinks, so this formula gets harder at a much smaller ``w``.

    ``c`` shifts x, so the root lies at ``x = c``, and the noise moves with it.
    """

    number = (3, 2, 2, 5)
    name = "Log-scale smooth noise - power"
    stable_id = "jkn8g37j"
    param_names = ("w", "s")
    param_conditions = (LogScaleSmoothNoisePowerParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, w: float, s: float) -> float:
        """Evaluate the signed power of ``u`` with the power ``exp(w*L(u, s))``; the signed power is 0 at ``u = 0``."""
        u = x - c
        return signed_power(u, math.exp(w * log_scale_smooth_noise(u, s)))

    def interval_bounds(self, w: float, s: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 that sweeps ``w`` on a logarithmic scale up to 1, and 1 for the strongest noise.

        - The recipe up to ``w = 1`` starts at 10^-3: with weaker noise, the formula gives nearly the same test problems
          as `LogScaleSmoothNoiseMultiplicative`, whose recipe for weak noise covers that range.
        - The recipe for the strongest noise sweeps ``w`` linearly, because the largest valid ``w``, `_HIGHEST_W`, lies
          less than half a decade above 1. This recipe holds the hardest test problems.
        - ``s`` stops at 10^2, because above about ``s = 3`` it hardly changes the test problems.
        """
        s_axis = ParamAxis("s", -1.0, 2.0, 0.1, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(ParamAxis("w", -3.0, 0.0, 0.05, ParamNotation.POW10), s_axis),
                n_tuples=300,
                summary=(
                    "Weak to moderate noise, starting from nearly a straight line. The difficulty rises steeply with "
                    "the noise."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("w", 1.0, 3.0, 0.05), s_axis),
                n_tuples=60,
                summary=(
                    "Strong noise, up to the strongest that the formula allows. It gives the hardest test problems of "
                    "this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, w: float, s: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogScaleSmoothNoisePowerParamConditions
        if not 0.0 < w <= _HIGHEST_W:
            return ParamTupleValidity.new_invalid(conditions.W_IS_IN_RANGE)
        elif not 0.0 < s <= HIGHEST_LOG_SCALE_SMOOTH_NOISE_FREQUENCY:
            return ParamTupleValidity.new_invalid(conditions.S_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # At abs(u) = 1, f is 1 or -1 at every power.
        FormulaTestCase.value(params={"w": 1.0, "s": 3.0}, x=1.0, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"w": 1.0, "s": 3.0}, x=-1.0, c=0.0, expected=-1.0),
        # At abs(u) = 1/2 and s = 2, the noise is the noise value of the integer -2.
        FormulaTestCase.value(
            params={"w": 1.0, "s": 2.0},
            x=0.5,
            c=0.0,
            expected=0.5 ** math.exp(centered_uniform_noise(-2.0)),
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"w": 1.0, "s": 2.0},
            x=-0.5,
            c=0.0,
            expected=-(0.5 ** math.exp(centered_uniform_noise(-2.0))),
            rtol=1e-14,
        ),
        FormulaTestCase.value(params={"w": 1.0, "s": 2.0}, x=0.25, c=0.25, expected=0.0),  # x is the root
        FormulaTestCase.value(
            params={"w": 1.0, "s": 2.0},
            x=0.25,
            c=-0.25,
            expected=0.5 ** math.exp(centered_uniform_noise(-2.0)),
            rtol=1e-14,
        ),  # c moves the root and the noise
        FormulaTestCase.invalid(params={"w": 0.0, "s": 1.0}),
        FormulaTestCase.invalid(params={"w": 3.5, "s": 1.0}),
        FormulaTestCase.invalid(params={"w": 1.0, "s": 0.0}),
        FormulaTestCase.invalid(params={"w": 1.0, "s": 2e9}),
        FormulaTestCase.interval_bounds(params={"w": 1.0, "s": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogScaleSmoothNoisePowerPresentation(FormulaPresentation, formula=LogScaleSmoothNoisePower):
    """This class declares what a reader sees of `LogScaleSmoothNoisePower`."""

    param_presentations = (
        ParamPresentation(
            "w",
            latex_symbol="w",
            meaning=r"The strength of the noise: the power lies within $e^{-\param{w}}$ and $e^{\param{w}}$.",
        ),
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=r"The frequency of the noise: the number of new noise values each time $|\x - \c|$ halves.",
        ),
    )
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{p}", r"\exp\left(\param{w} \logscalesmoothnoise{\tmp{u}}{\param{s}}\right)"),
    )
    expression = r"\signedpower{\tmp{u}}{\tmp{p}}"
    interval = "[-1, 1]"
    summary = (
        "A root whose power goes up and down as x approaches it, in a pattern that looks alike at every scale, so the "
        "root is flat at some scales and steep at others."
    )
    notes = (
        r"Where the power $\tmp{p}$ is above 1, the root looks flat at that scale, and where it is below 1, the root "
        "looks steep.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
