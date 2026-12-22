"""This module holds the shared recipes of the densities with half-line support."""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# These are the closing sentences of the 2 recipes' summaries, for a density that has a pole at the support's end at
# some values of its shape parameters.
REMARKS_OF_DENSITY_WITH_POLES = (
    "Densities with a pole there are left out, and the flatter a density is there, the harder the test problems.",
    "That also allows densities with a pole at the support's lower end.",
)

# These are the closing sentences of a recipe's summary that several densities share.
HARDER_NEAR_NORMAL_BELL_REMARK = "Test problems get harder as the density gets closer to a normal bell."
EASIER_INSIDE_SUPPORT_REMARK = (
    "Test problems are mostly easier than with an interval that starts at the support's lower end."
)

# This is the step of the recipes' logarithmic axes.
LOG10_STEP = 0.05

# These are the ranges of the base-10 exponents of the distances from the root to the bounds:
# - of d2, to the upper bound;
# - of d1, to a lower bound inside the support; this range ends 1 step before d1 = 1, which puts the bound on the
#   support's end.
LOG10_RANGE_OF_D2 = (-2.0, 2.0)
LOG10_RANGE_OF_D1_INSIDE = (-2.0, -0.05)


def half_line_recipes(
    *,
    shape_axes_at_end: tuple[ParamAxis, ...],
    shape_axes_inside: tuple[ParamAxis, ...],
    n_tuples_at_end: int,
    n_tuples_inside: int,
    highest_log10_r_at_end: float = 0.0,
    highest_log10_r_inside: float = 2.0,
    remarks: tuple[str, str],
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
        remarks: The closing sentences of the 2 recipes' summaries, such as on the difficulty of their test problems:
            with the bound at the end, and inside.
    """
    d2_axis = ParamAxis("d2", *LOG10_RANGE_OF_D2, LOG10_STEP, ParamNotation.POW10)
    return (
        ParamSubsetGrid(
            axes=(
                *shape_axes_at_end,
                ParamAxis("r", -2.0, highest_log10_r_at_end, LOG10_STEP, ParamNotation.POW10),
                ParamAxis("d1", 1.0, 1.0, 1.0),
                d2_axis,
            ),
            n_tuples=n_tuples_at_end,
            summary=f"The interval starts at the support's lower end. {remarks[0]}",
        ),
        ParamSubsetGrid(
            axes=(
                *shape_axes_inside,
                ParamAxis("r", -2.0, highest_log10_r_inside, LOG10_STEP, ParamNotation.POW10),
                ParamAxis("d1", *LOG10_RANGE_OF_D1_INSIDE, LOG10_STEP, ParamNotation.POW10),
                d2_axis,
            ),
            n_tuples=n_tuples_inside,
            summary=f"The interval starts inside the support. {remarks[1]}",
        ),
    )
