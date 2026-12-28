"""This module holds the parameters and the presentation texts that the density and the CDF formulas share."""

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    shifted_or_stretched_position_and_offsets_note,
    shifts_or_stretches_x_note,
)
from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
from sunnbear._core.problems.presentation import ParamPresentation

# `ROOT_AND_DISTANCE_PARAM_NAMES` names the last 3 parameters of every density and CDF formula: the root and the 2
# distances from the root to the bounds. In the parameter tuple, they come after the distribution's shape parameters.
ROOT_AND_DISTANCE_PARAM_NAMES = ("r", "d1", "d2")

# `ROOT_AND_DISTANCE_PARAM_PRESENTATIONS` presents the parameters `ROOT_AND_DISTANCE_PARAM_NAMES` to a reader, for a
# density or CDF formula whose interval is `interval_around_root`.
ROOT_AND_DISTANCE_PARAM_PRESENTATIONS = (
    ParamPresentation(
        "r", latex_symbol="r", meaning=r"The location of the root on the distribution's own x-axis, at $\c = 0$."
    ),
    ParamPresentation(
        "d1",
        latex_symbol="d_1",
        meaning=(
            r"The distance from the root to the lower bound, as a multiple of $|\param{r}|$, the root's distance to 0."
        ),
    ),
    ParamPresentation(
        "d2",
        latex_symbol="d_2",
        meaning=(
            r"The distance from the root to the upper bound, as a multiple of $|\param{r}|$, the root's distance to 0."
        ),
    ),
)

# This is the LaTeX form of the interval of `interval_around_root`.
INTERVAL_AROUND_ROOT_LATEX = r"[\param{r} - \param{d1} |\param{r}|, \param{r} + \param{d2} |\param{r}|]"

# This is the note of every density and CDF formula on where its root lies.
ROOT_MOVES_BY_C_NOTE = root_moves_by_c_note(r"\param{r}")

# This is the note of every density and CDF formula that shifts x, on how it computes the offset of x from the root.
OFFSET_FROM_ROOT_NOTE = offset_from_root_note(r"\param{r}")

# This is the note of every density and CDF formula that declares `ShiftsOrStretchesX`, on how c moves the function.
SHIFTS_OR_STRETCHES_X_NOTE = shifts_or_stretches_x_note(domain_name="support")

# This is the note of every density and CDF formula that declares `ShiftsOrStretchesX`, on how it computes u and the
# offset from the root.
SHIFTS_OR_STRETCHES_X_OFFSET_NOTE = shifted_or_stretched_position_and_offsets_note(domain_name="support")

# This is the note of every formula whose support has an end, on the values of p at the end and past it.
SUPPORT_END_NOTE = (
    r"At an end of its support, $\fn{p}$ takes its limit from inside the support, capped at $10^{100}$ where that "
    r"limit is a pole; past the end, $\fn{p}$ is 0."
)

# This is the note of every CDF formula that computes f with its distribution's CDF difference, the function that
# `make_cdf_difference` builds.
CDF_DIFFERENCE_NOTE = (
    r"Next to the root, $f$ is computed as the integral of the density $\fn{F}'$ from $\param{r}$ to "
    r"$\param{r} + \Delta$, with $\Delta$ the offset from the root, by Gauss-Legendre quadrature, so that $f$ keeps "
    r"full precision; further from the root, as the difference of 2 tail probabilities on the root's side: of "
    r"$\fn{F}$ where $\fn{F}(\param{r}) \le 1/2$, and of $1 - \fn{F}$ otherwise."
)

# This is the note of every CDF formula whose support has an end, on the values of F past an end.
CDF_SUPPORT_END_NOTE = r"Past an end of its support, $\fn{F}$ is 0 below the support and 1 above it."

# This is a shared sentence of the densities' recipe summaries.
HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK = (
    "Test problems get harder as the interval extends further into the tail."
)

# This is the closing sentence of the summary of every recipe whose intervals reach up to
# `HIGHEST_LOG10_DISTANCE_ALONG_TAIL`, except where validation rejects most of the widest intervals, because they also
# hold a 2nd root.
LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK = "For the widest intervals, the difficulty levels off."


def log_density_ratio_note(
    log_density_ratio_latex: str, *, symbol_definitions: tuple[tuple[str, str], ...] = ()
) -> str:
    r"""Return the note of a density formula that computes f from the logarithm ``D`` of the ratio of the 2 values of p.

    The note calls the offset from the root ``\Delta``, which another note of the formula explains.

    Args: log_density_ratio_latex: ``D`` in the form that the formula computes, as LaTeX without dollar signs.
        symbol_definitions: The other symbol_definitions of that form, each a pair of the symbol and its definition, as
        LaTeX without dollar signs.
    """
    definitions = "".join(f"${symbol} = {definition}$ and " for symbol, definition in symbol_definitions)
    return (
        r"$f$ is computed as $$\fn{p}(\param{r}) \left(e^{D} - 1\right),$$ with "
        rf"$$D = {log_density_ratio_latex},$$ where {definitions}"
        r"$\Delta$ is the offset from the root. $D$ equals "
        r"$\ln(\fn{p}(\param{r} + \Delta)) - \ln(\fn{p}(\param{r}))$, in a form that keeps full precision next to the "
        r"root. Where $D > \ln(2)$, the 2 values of $\fn{p}$ differ by more than a factor 2, and they are subtracted."
    )
