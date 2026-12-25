"""This formula is Stirling's approximation of the factorial, minus its value at the root: ``S(y) - S(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    HALF_LINE_POSITION_LATEX,
    shifted_or_stretched_position_and_offsets,
    shifted_or_stretched_position_and_offsets_note,
    shifts_or_stretches_x_note,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES, log_position_ratio

# `_HIGHEST_N_DECADES_OF_S` limits ``S`` to the square root of ``10^HIGHEST_N_DECADES_OF_FUNCTION_VALUES``, because
# some solvers square the function's values.
_HIGHEST_N_DECADES_OF_S = 0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES


class StirlingsApproximation(Formula):
    """`StirlingsApproximation` is ``S(y) - S(r)`` on ``[0, b]``, with ``S(y) = sqrt(2*pi*y)*(y/e)^y``.

    ``S`` approximates the factorial ``y!`` for a large ``y``. ``S`` always increases: it starts at 0 with a vertical
    tangent, bends into a gentle rise, and then grows faster than any exponential.

    - ``r`` is the root at ``c = 0``.
    - ``b`` is the upper bound of the interval, above ``r``.

    ``c`` moves the root to ``x = r + c``. ``y`` is x, shifted for ``c <= 0`` and stretched about 0 for ``c > 0``, so
    that the end of the domain at 0 never moves into the interval; `shifted_or_stretched_position_and_offsets` computes
    ``y``.

    The root stays inside the interval, so ``c`` is at least ``-r``, and a shift takes ``y`` up to at most ``b + r``.
    The parameter conditions therefore limit ``S(b + r)``.

    With ``u = y - r``, the formula computes the difference as ``S(r)*expm1(log(S(y)/S(r)))``, with
    ``log(S(y)/S(r)) = (y + 1/2)*log(y/r) + u*(log(r) - 1)``, which keeps full precision next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §5.11(i). https://dlmf.nist.gov/5.11
    """

    number = (2, 7, 2, 2)
    name = "Stirling's approximation"
    stable_id = "a7vaowg9"
    param_names = ("r", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, b: float) -> float:
        """Evaluate ``S(y) - S(r)`` as ``S(r)*expm1(log(S(y)/S(r)))``, and as ``-S(r)`` at ``y = 0``."""
        y, _, u = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        level = math.sqrt(2.0 * math.pi * r) * math.exp(r * (math.log(r) - 1.0))
        if y == 0.0:
            return -level
        else:
            return level * math.expm1((y + 0.5) * log_position_ratio(y, u, r) + u * (math.log(r) - 1.0))

    def interval_bounds(self, r: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: roots next to the vertical tangent at 0, and roots further right on wide intervals.

        - Next to the vertical tangent: ``r`` from 2^-20 to 2^-4, and ``b`` from 1 to 64. ``r`` goes no
          lower, because a root closer to 0 allows a narrower range of ``c`` than a valid test problem needs, and the
          test problems don't get harder.
        - Further right, on wide intervals: ``r`` from 2^-3 to 2^5, and ``b`` from 35 to 60. The
          highest ``b`` is the last multiple of 5 at which the parameter conditions hold for every ``r``.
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

    def is_param_tuple_valid(self, r: float, b: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not 0.0 < r < b:
            return False
        else:
            # at the upper bound, a shift takes y up to b + r, because c stays above -r
            y = b + r
            log10_of_s = 0.5 * math.log10(2.0 * math.pi * y) + y * math.log10(y / math.e)
            return log10_of_s <= _HIGHEST_N_DECADES_OF_S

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
        # c = 1 stretches x about 0 by the factor 1/2, so x = 4 is y = 2
        FormulaTestCase.value(
            params={"r": 1.0, "b": 8.0},
            x=4.0,
            c=1.0,
            expected=8.0 * math.sqrt(math.pi) / math.e**2 - math.sqrt(2.0 * math.pi) / math.e,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"r": 0.0, "b": 8.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 8.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"r": 1.0, "b": 128.0}),  # S gets too large at the upper bound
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
        (r"\tmp{y}", HALF_LINE_POSITION_LATEX),
        (r"\tmp{u}", r"\tmp{y} - \param{r}"),
    )
    expression = r"\fn{S}(\tmp{y}) - \fn{S}(\param{r})"
    interval = r"[0, \param{b}]"
    summary = (
        "Stirling's approximation of the factorial minus a level, with 1 root. The function starts at 0 with a "
        "vertical tangent, bends into a gentle rise, and then grows faster than any exponential."
    )
    notes = (
        r"$\fn{S}(\x)$ approximates the factorial $\x!$ for a large $\x$. Next to 0, $\fn{S}$ differs from the "
        r"factorial: the factorial starts at 1, and $\fn{S}$ starts at 0.",
        shifts_or_stretches_x_note(),
        r"The difference is computed as $$\fn{S}(\param{r}) \left(\frac{\fn{S}(\tmp{y})}{\fn{S}(\param{r})} - "
        r"1\right),$$ where the logarithm of the ratio is $$\left(\tmp{y} + \frac{1}{2}\right) "
        r"\ln\left(\frac{\tmp{y}}{\param{r}}\right) + \tmp{u} (\ln(\param{r}) - 1).$$ A single "
        "function computes the ratio minus 1 from this logarithm, so that the difference keeps full precision next to "
        "the root.",
        shifted_or_stretched_position_and_offsets_note(),
    )
    param_conditions = (
        r"$0 < \param{r} < \param{b}$, so that the root lies inside the interval",
        r"$\fn{S}(\param{b} + \param{r}) \le 10^{150}$, because some solvers square the function's values, and "
        r"$\c$ can take $\tmp{y}$ up to $\param{b} + \param{r}$",
    )
    effect_of_c = ShiftsOrStretchesX()
