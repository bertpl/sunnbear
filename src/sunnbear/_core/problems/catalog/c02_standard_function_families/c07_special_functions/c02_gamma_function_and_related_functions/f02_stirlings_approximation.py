"""This formula is Stirling's approximation of the factorial, minus its value at the root: ``S(u) - S(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    HALF_LINE_POSITION_LATEX,
    shifted_or_stretched_position_and_offsets,
    shifted_or_stretched_position_and_offsets_note,
    shifts_or_stretches_x_note,
)
from sunnbear._core.problems.catalog.presentation_notes import root_moves_by_c_note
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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import log_position_ratio


class StirlingsApproximationParamConditions(ParamConditionsEnum):
    """`StirlingsApproximationParamConditions` holds the conditions on the parameters of `StirlingsApproximation`."""

    ROOT_IS_INSIDE_INTERVAL = r"$0 < \param{r} < \param{b}$, so that the root lies inside the interval"


class StirlingsApproximation(Formula):
    """`StirlingsApproximation` is ``S(u) - S(r)`` on ``[0, b]``, with ``S(u) = sqrt(2*pi*u)*(u/e)^u``.

    ``S`` approximates the factorial ``u!`` for a large ``u``. ``S`` always increases: it starts at 0 with a vertical
    tangent, bends into a gentle rise, and then grows faster than any exponential.

    - ``r`` is the root at ``c = 0``.
    - ``b`` is the upper bound of the interval, above ``r``.

    ``c`` moves the root to ``x = r + c``. ``u`` is x, shifted for ``c <= 0`` and stretched about 0 for ``c > 0``, so
    that the end of the domain at 0 never moves into the interval; `shifted_or_stretched_position_and_offsets` computes
    ``u``.

    With ``offset = u - r``, the formula computes the difference as ``S(r)*expm1(log(S(u)/S(r)))``, with
    ``log(S(u)/S(r)) = (u + 1/2)*log(u/r) + offset*(log(r) - 1)``, which keeps full precision next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §5.11(i). https://dlmf.nist.gov/5.11
    """

    number = (2, 7, 2, 2)
    name = "Stirling's approximation"
    stable_id = "a7vaowg9"
    param_names = ("r", "b")
    param_conditions = (StirlingsApproximationParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, b: float) -> float:
        """Evaluate ``S(u) - S(r)`` as ``S(r)*expm1(log(S(u)/S(r)))``, and as ``-S(r)`` at ``u = 0``."""
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        level = math.sqrt(2.0 * math.pi * r) * math.exp(r * (math.log(r) - 1.0))
        if u == 0.0:
            return -level
        else:
            return level * math.expm1((u + 0.5) * log_position_ratio(u, offset, r) + offset * (math.log(r) - 1.0))

    def interval_bounds(self, r: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: roots next to the vertical tangent at 0, and roots further right on wide intervals.

        - Next to the vertical tangent: ``r`` from 2^-20 to 2^-4, and ``b`` from 1 to 64. ``r`` goes no
          lower, because a root closer to 0 allows a narrower range of ``c`` than a valid test problem needs, and the
          test problems don't get harder.
        - Further right, on wide intervals: ``r`` from 2^-3 to 2^5, and ``b`` from 35 to 60.

          The highest ``b`` is the last multiple of 5 at which ``f`` never exceeds `HIGHEST_ABS_FUNCTION_VALUE` for any
          ``r`` of the recipe. ``f`` is largest at the highest ``u``, which is at most ``b + r``, because ``c`` stays
          above ``-r``.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", -20.0, -4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 6.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The root lies next to the vertical tangent at 0. The further the interval extends into the range "
                    "of steep growth, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -3.0, 5.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 35.0, 60.0, 5.0),
                ),
                summary=(
                    "The root lies between the gentle rise and the steep growth, and the interval extends extremely "
                    "far into the range of steep growth."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = StirlingsApproximationParamConditions
        if not 0.0 < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"r": 1.0, "b": 8.0}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": 1.0, "b": 8.0}, x=2.0, c=1.0, expected=0.0),
        # -S(1) = -sqrt(2*pi)/e, at the end of the domain
        FormulaTestCase.value(
            params={"r": 1.0, "b": 8.0}, x=0.0, c=0.0, expected=-math.sqrt(2.0 * math.pi) / math.e, rtol=1e-15
        ),
        # S(2) - S(1) = 8*sqrt(pi)/e^2 - sqrt(2*pi)/e
        FormulaTestCase.value(
            params={"r": 1.0, "b": 8.0},
            x=2.0,
            c=0.0,
            expected=8.0 * math.sqrt(math.pi) / math.e**2 - math.sqrt(2.0 * math.pi) / math.e,
            rtol=1e-14,
        ),
        # c = 1 stretches x about 0 by the factor 1/2, so x = 4 is u = 2
        FormulaTestCase.value(
            params={"r": 1.0, "b": 8.0},
            x=4.0,
            c=1.0,
            expected=8.0 * math.sqrt(math.pi) / math.e**2 - math.sqrt(2.0 * math.pi) / math.e,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"r": 0.0, "b": 8.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 8.0, "b": 8.0}),
        FormulaTestCase.interval_bounds(params={"r": 1.0, "b": 8.0}, expected=(0.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class StirlingsApproximationPresentation(FormulaPresentation, formula=StirlingsApproximation):
    """This class declares what a reader sees of `StirlingsApproximation`."""

    param_presentations = (
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = (
        (r"\fn{S}(\x)", r"\sqrt{2 \pi \x} \left(\frac{\x}{e}\right)^{\x}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{S}(\tmp{u}) - \fn{S}(\param{r})"
    interval = r"[0, \param{b}]"
    summary = (
        "Stirling's approximation of the factorial minus a level, with 1 root. The function starts at 0 with a "
        "vertical tangent, bends into a gentle rise, and then grows faster than any exponential."
    )
    notes = (
        r"$\fn{S}(\x)$ approximates the factorial $\x!$ for a large $\x$. Next to 0, $\fn{S}$ differs from the "
        r"factorial: the factorial starts at 1, and $\fn{S}$ starts at 0.",
        root_moves_by_c_note(r"\param{r}"),
        shifts_or_stretches_x_note(),
        shifted_or_stretched_position_and_offsets_note(),
        r"$f$ is computed as $$\fn{S}(\param{r}) \left(\frac{\fn{S}(\tmp{u})}{\fn{S}(\param{r})} - 1\right),$$ where "
        r"the logarithm of the ratio is $$\left(\tmp{u} + \frac{1}{2}\right) \ln\left(\frac{\tmp{u}}{\param{r}}\right) "
        r"+ \Delta (\ln(\param{r}) - 1).$$ A single function computes the ratio minus 1 from this logarithm, so that "
        r"the difference keeps full precision next to the root.",
    )
    effect_of_c = ShiftsOrStretchesX()
