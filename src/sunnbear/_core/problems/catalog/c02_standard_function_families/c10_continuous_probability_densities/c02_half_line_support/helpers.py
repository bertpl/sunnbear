"""This module holds what the densities with half-line support share: their recipes and the LaTeX of the position y.

The recipes put the root at ``r > 0`` and the bounds ``d1`` and ``d2`` times ``r`` from the root, and split on where
the lower bound lies:

- **at the support's end,** ``d1 = 1``, only for shapes whose density has no pole at the end;
- **inside the support,** ``d1 < 1``.
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# This is the LaTeX form of y, the position of x on the density's own axis: x stretched about the support's end 0 for
# c > 0, and shifted for c <= 0, as `domain_aware_position` computes it on a half-line.
HALF_LINE_POSITION_LATEX = (
    r"\begin{cases} \frac{\param{r}}{\param{r} + \c} \x & \text{for}\: \c > 0 \\ \x - \c & \text{for}\: \c \le 0 "
    r"\end{cases}"
)

# This is the step of the recipes' logarithmic axes.
LOG10_STEP = 0.05

# These are the ranges of the base-10 exponents of the distances from the root to the bounds:
# - to the upper bound;
# - to a lower bound inside the support, which ends 1 step before d1 = 1, the bound on the support's end.
LOG10_RANGE_OF_D2 = (-2.0, 2.0)
LOG10_RANGE_OF_D1_INSIDE = (-2.0, -0.05)


def half_line_recipes(
    *,
    shape_axes_at_end: tuple[ParamAxis, ...],
    shape_axes_inside: tuple[ParamAxis, ...],
    n_tuples: tuple[int, int],
    highest_log10_r_at_end: float = 0.0,
    highest_log10_r_inside: float = 2.0,
    reason_at_end: str = "",
) -> tuple[ParamRecipe, ...]:
    """Return the 2 recipes of a density with half-line support: the lower bound at the support's end, and inside it.

    Args:
        shape_axes_at_end: The axes of the formula's shape parameters in the recipe with the bound at the support's
            end, which leave out every shape whose density has a pole there.
        shape_axes_inside: The axes of the formula's shape parameters in the recipe with the bound inside the support.
        n_tuples: The numbers of tuples of the 2 recipes: at the end and inside.
        highest_log10_r_at_end: The exponent of the largest ``r`` with the bound at the end.
        highest_log10_r_inside: The exponent of the largest ``r`` with the bound inside.
        reason_at_end: The sentence that the summary of the recipe at the end adds, on its ranges, or "".
    """
    d2_axis = ParamAxis("d2", *LOG10_RANGE_OF_D2, LOG10_STEP, ParamNotation.POW10)
    shapes_at_end = "".join(rf"$\param{{{axis.param_name}}}$, " for axis in shape_axes_at_end)
    shapes_inside = "".join(rf"$\param{{{axis.param_name}}}$, " for axis in shape_axes_inside)
    summary_at_end = (
        rf"The lower bound on the support's end, $\param{{d1}} = 1$: {shapes_at_end}$\param{{r}}$ and "
        rf"$\param{{d2}}$."
    )
    if reason_at_end:
        summary_at_end += " " + reason_at_end
    return (
        ParamSubsetGrid(
            axes=(
                *shape_axes_at_end,
                ParamAxis("r", -2.0, highest_log10_r_at_end, LOG10_STEP, ParamNotation.POW10),
                ParamAxis("d1", 1.0, 1.0, 1.0),
                d2_axis,
            ),
            n_tuples=n_tuples[0],
            summary=summary_at_end,
        ),
        ParamSubsetGrid(
            axes=(
                *shape_axes_inside,
                ParamAxis("r", -2.0, highest_log10_r_inside, LOG10_STEP, ParamNotation.POW10),
                ParamAxis("d1", *LOG10_RANGE_OF_D1_INSIDE, LOG10_STEP, ParamNotation.POW10),
                d2_axis,
            ),
            n_tuples=n_tuples[1],
            summary=(
                rf"The lower bound inside the support, $\param{{d1}} < 1$: {shapes_inside}$\param{{r}}$, "
                rf"$\param{{d1}}$ and $\param{{d2}}$."
            ),
        ),
    )
