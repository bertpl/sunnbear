"""This formula is the line ``u = x - c`` plus smooth noise that looks alike at every scale around ``x = c``."""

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
)

# The noise term lies within ``-w`` and ``w``, and the line is -1 and 1 at the bounds at ``c = 0``. Up to this ``w``,
# f therefore keeps its signs at both bounds.
_HIGHEST_W = 1.0


class LogScaleSmoothNoiseAdditiveParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `LogScaleSmoothNoiseAdditive`."""

    W_IS_IN_RANGE = r"$0 < \param{w} \le 1$, so that $f$ keeps its signs at both bounds at $\c = 0$"
    S_IS_IN_RANGE = r"$0 < \param{s} \le 10^9$, the largest frequency of the log-scale smooth noise"


class LogScaleSmoothNoiseAdditive(Formula):
    """`LogScaleSmoothNoiseAdditive` is ``u + w*L(u, s)`` with ``u = x - c``, on ``[-1, 1]``.

    ``L`` is `log_scale_smooth_noise`: smooth noise within [-1, 1] that goes through ``s`` new noise values each time
    ``abs(u)`` halves, and is the same on both sides of ``u = 0``.

    ``w`` is the strength of the noise. Where ``abs(u)`` is large compared with ``w``, f is close to the line. Where
    ``abs(u)`` is below about ``w``, the noise is larger than the line, so f changes sign many times around ``x = c``.

    The noise keeps its size as ``abs(u)`` shrinks, so these sign changes continue down to the smallest ``abs(u)``, and
    f has no limit at ``x = c``. Its value there is 0, the value of ``L`` at 0.

    ``s`` is the frequency of the noise: a larger ``s`` puts more sign changes between 2 values of ``abs(u)``.

    ``c`` shifts x, and the noise moves with it. The noise is smooth, so the values of f at the bounds change smoothly
    with ``c``.
    """

    number = (3, 2, 2, 3)
    name = "Log-scale smooth noise - additive"
    stable_id = "oazvncd4"
    param_names = ("w", "s")
    param_conditions = (LogScaleSmoothNoiseAdditiveParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, w: float, s: float) -> float:
        """Evaluate the line plus the noise, which is 0 at ``u = 0``."""
        u = x - c
        return u + w * log_scale_smooth_noise(u, s)

    def interval_bounds(self, w: float, s: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 1 recipe that sweeps both parameters over the range in which they change the test problems.

        - ``w`` starts where candidate validation rejects some of the test problems as linear; at a small ``s``,
          validation still rejects some of them at a larger ``w``.
        - ``s`` stops at 10^6, because at a larger ``s`` the test problems hardly get harder.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("w", -11.0, 0.0, 0.1, ParamNotation.POW10),
                    ParamAxis("s", -1.0, 6.0, 0.1, ParamNotation.POW10),
                ),
                n_tuples=400,
                summary=(
                    "From nearly a straight line to noise as strong as the line itself, and from low to high "
                    "frequency of the noise. The difficulty rises with the strength of the noise, except at a very "
                    "low frequency, and with its frequency, except for very weak noise."
                ),
            ),
        )

    def check_param_tuple_validity(self, w: float, s: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogScaleSmoothNoiseAdditiveParamConditions
        if not 0.0 < w <= _HIGHEST_W:
            return ParamTupleValidity.new_invalid(conditions.W_IS_IN_RANGE)
        elif not 0.0 < s <= HIGHEST_LOG_SCALE_SMOOTH_NOISE_FREQUENCY:
            return ParamTupleValidity.new_invalid(conditions.S_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # At abs(u) = 1, the noise is the noise value of the integer 0, at every s.
        FormulaTestCase.value(
            params={"w": 0.5, "s": 3.0}, x=1.0, c=0.0, expected=1.0 + 0.5 * centered_uniform_noise(0.0)
        ),
        FormulaTestCase.value(
            params={"w": 0.5, "s": 3.0}, x=-1.0, c=0.0, expected=-1.0 + 0.5 * centered_uniform_noise(0.0)
        ),
        # At u = 1/2 and s = 2, the noise is the noise value of the integer -2.
        FormulaTestCase.value(
            params={"w": 0.5, "s": 2.0}, x=0.5, c=0.0, expected=0.5 + 0.5 * centered_uniform_noise(-2.0)
        ),
        FormulaTestCase.value(params={"w": 0.5, "s": 2.0}, x=0.25, c=0.25, expected=0.0),  # the noise is 0 at u = 0
        FormulaTestCase.value(
            params={"w": 0.5, "s": 2.0}, x=0.25, c=-0.25, expected=0.5 + 0.5 * centered_uniform_noise(-2.0)
        ),  # c moves the line and the noise
        FormulaTestCase.invalid(params={"w": 0.0, "s": 1.0}),
        FormulaTestCase.invalid(params={"w": 1.5, "s": 1.0}),
        FormulaTestCase.invalid(params={"w": 0.5, "s": 0.0}),
        FormulaTestCase.invalid(params={"w": 0.5, "s": 2e9}),
        FormulaTestCase.interval_bounds(params={"w": 0.5, "s": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogScaleSmoothNoiseAdditivePresentation(FormulaPresentation, formula=LogScaleSmoothNoiseAdditive):
    """This class declares what a reader sees of `LogScaleSmoothNoiseAdditive`."""

    param_presentations = (
        ParamPresentation(
            "w",
            latex_symbol="w",
            meaning="The strength of the noise: the largest absolute value that the noise term takes.",
        ),
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=r"The frequency of the noise: the number of new noise values each time $|\x - \c|$ halves.",
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u} + \param{w} \logscalesmoothnoise{\tmp{u}}{\param{s}}"
    interval = "[-1, 1]"
    summary = "A straight line plus smooth noise that looks alike at every scale around the line's root."
    notes = (
        r"Where $|\tmp{u}|$ is below about $\param{w}$, the noise is larger than the line, so $f$ changes sign many "
        r"times around $\x = \c$.",
        r"The noise keeps its size as $|\tmp{u}|$ shrinks, so the sign changes continue down to the smallest "
        r"$|\tmp{u}|$, and $f$ has no limit at $\x = \c$, where its value is 0.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
