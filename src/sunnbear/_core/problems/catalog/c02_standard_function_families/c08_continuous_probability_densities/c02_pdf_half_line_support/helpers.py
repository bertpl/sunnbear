"""This module holds the shared recipes of the densities with half-line support."""

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    HIGHEST_LOG10_DISTANCE_ALONG_TAIL,
    LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK,
)
from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# These are sentences of the 2 recipes' summaries, for a density that has a pole at the support's end at
# some values of its shape parameters.
REMARK_AT_END_OF_DENSITY_WITH_POLES = (
    "Densities with a pole there are left out, and the flatter a density is there, the harder the test problems."
)
REMARK_INSIDE_OF_DENSITY_WITH_POLES = "That also allows densities with a pole at the support's lower end."

# This is a shared sentence of the densities' recipe summaries.
HARDER_NEAR_NORMAL_BELL_REMARK = "Test problems get harder as the density gets closer to a normal bell."

# These are the steps of the recipes' logarithmic axes. A `ParamSubsetGrid` needs more tuples than its longest axis has
# values (`ParamSubsetGrid.n_tuples` gives the limit), so ``d2``, which spans by far the widest range, takes a coarser
# step.
LOG10_STEP = 0.05
LOG10_STEP_OF_D2 = 0.2

# These are the ranges of the base-10 exponents of the distances from the root to the bounds:
# - of d2, to the upper bound;
# - of d1, to a lower bound inside the support; this range ends 1 step before d1 = 1, which puts the bound on the
#   support's end.
LOG10_RANGE_OF_D2 = (-2.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL)
LOG10_RANGE_OF_D1_INSIDE = (-2.0, -0.05)


def half_line_recipes(
    *,
    shape_axes_at_end: tuple[ParamAxis, ...],
    shape_axes_inside: tuple[ParamAxis, ...],
    n_tuples_at_end: int,
    n_tuples_inside: int,
    highest_log10_r_at_end: float = 0.0,
    highest_log10_r_inside: float = 2.0,
    remark_at_end: str,
    remark_inside: str,
) -> tuple[ParamRecipe, ...]:
    """Return the 2 recipes of a density with half-line support: the lower bound at the support's end, and inside it.

    Args:
        shape_axes_at_end: The axes of the formula's shape parameters in the recipe with the bound at the support's
            end, which leave out every shape whose density has a pole there.
        shape_axes_inside: The axes of the formula's shape parameters in the recipe with the bound inside the support.
        n_tuples_at_end: The number of tuples of the recipe with the bound at the end.
        n_tuples_inside: The number of tuples of the recipe with the bound inside.
        highest_log10_r_at_end: The exponent of the largest ``r`` with the bound at the end.
        highest_log10_r_inside: The exponent of the largest ``r`` with the bound inside.
        remark_at_end: One or more sentences of the summary of the recipe with the bound at the end, such as on the
            difficulty of its test problems.
        remark_inside: The same for the recipe with the bound inside.
    """
    d2_axis = ParamAxis("d2", *LOG10_RANGE_OF_D2, LOG10_STEP_OF_D2, ParamNotation.POW10)
    return (
        ParamSubsetGrid(
            axes=(
                *shape_axes_at_end,
                ParamAxis("r", -2.0, highest_log10_r_at_end, LOG10_STEP, ParamNotation.POW10),
                ParamAxis("d1", 1.0, 1.0, 1.0),
                d2_axis,
            ),
            n_tuples=n_tuples_at_end,
            summary=(
                f"The interval starts at the support's lower end. {remark_at_end} An interval that also holds the 2nd "
                "root, on the density's other flank, is left out."
            ),
        ),
        ParamSubsetGrid(
            axes=(
                *shape_axes_inside,
                ParamAxis("r", -2.0, highest_log10_r_inside, LOG10_STEP, ParamNotation.POW10),
                ParamAxis("d1", *LOG10_RANGE_OF_D1_INSIDE, LOG10_STEP, ParamNotation.POW10),
                d2_axis,
            ),
            n_tuples=n_tuples_inside,
            summary=f"The interval starts inside the support. {remark_inside} {LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}",
        ),
    )
