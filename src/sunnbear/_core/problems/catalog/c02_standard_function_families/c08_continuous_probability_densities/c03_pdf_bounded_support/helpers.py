"""This module holds the shared recipes of the densities with bounded support.

The category's docstring describes the interval of each kind of density.
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamProductGrid, ParamRecipe

# These are shared closing sentences of the densities' recipe summaries.
EASIER_WHEN_INTERVAL_STARTS_INSIDE_SUPPORT_REMARK = (
    "Test problems are mostly easier than with an interval that starts at the support's lower end."
)

# This is the step of the recipes' logarithmic axes.
LOG10_STEP = 0.05

# These are the ranges of the base-10 exponents of the distances from the root to the bounds of a density with 2
# support ends:
# - of d2, to the upper bound:
#   - it starts at 10^-6, so that for a root next to the lower end, where upper end - r is about the support's width,
#     the upper bound comes as close to the root as the lower bound does;
#   - its last value, 1, puts the bound on the upper end;
#   - it steps by `LOG10_STEP_OF_D2_TWO_ENDED`, so that every recipe of these densities, even the one with
#     the smallest `n_tuples`, can use every value of the axis of d2;
# - of d1, to a lower bound inside the support; this range ends 1 step before d1 = 1, which puts the bound on the lower
#   end.
LOG10_RANGE_OF_D2_TWO_ENDED = (-6.0, 0.0)
LOG10_STEP_OF_D2_TWO_ENDED = 0.1
LOG10_RANGE_OF_D1_INSIDE = (-2.0, -0.05)

# These are the ranges of the periodic densities' exponents, with the root on the falling flank, r > 0; the distances
# start at 10^-3, so that for a root next to pi a bound comes within about 0.003 of it:
# - of r, up to 10^0.45, just below pi;
# - of d2, to the upper bound;
# - of d1 before the mode, whose last value, 1, puts the lower bound on the mode;
# - of d1 past the mode, up to 10^0.3, about 2, where the lower bound reaches the 2nd root at -r.
LOG10_RANGE_OF_R_PERIODIC = (-2.0, 0.45)
LOG10_RANGE_OF_D2_PERIODIC = (-3.0, 2.0)
LOG10_RANGE_OF_D1_BEFORE_MODE = (-3.0, 0.0)
LOG10_RANGE_OF_D1_PAST_MODE = (0.05, 0.3)


def two_ended_recipe(
    *,
    shape_axes: tuple[ParamAxis, ...],
    r_axis: ParamAxis,
    is_bound_at_lower_end: bool,
    n_tuples: int,
    summary_start: str | None = None,
    remark: str,
) -> ParamRecipe:
    """Return a recipe of a density with 2 support ends: the lower bound on the lower end, or inside the support.

    Args:
        shape_axes: The axes of the formula's shape parameters.
        r_axis: The axis of ``r``.
        is_bound_at_lower_end: Whether the lower bound lies on the lower end, ``d1 = 1``, or inside the support.
        n_tuples: The number of tuples.
        summary_start: The 1st sentence of the recipe's summary, or None for the sentence that says where the interval
            starts.
        remark: The closing sentence of the summary, such as on the difficulty of the recipe's test problems.
    """
    if is_bound_at_lower_end:
        d1_axis = ParamAxis("d1", 1.0, 1.0, 1.0)
        interval_sentence = "The interval starts at the support's lower end."
    else:
        d1_axis = ParamAxis("d1", *LOG10_RANGE_OF_D1_INSIDE, LOG10_STEP, ParamNotation.POW10)
        interval_sentence = "The interval starts inside the support."
    d2_axis = ParamAxis("d2", *LOG10_RANGE_OF_D2_TWO_ENDED, LOG10_STEP_OF_D2_TWO_ENDED, ParamNotation.POW10)
    return ParamProductGrid(
        axes=(*shape_axes, r_axis, d1_axis, d2_axis),
        n_tuples=n_tuples,
        summary=f"{summary_start if summary_start is not None else interval_sentence} {remark}",
    )


def periodic_recipes(
    *, shape_axis: ParamAxis, n_tuples_before_mode: int, n_tuples_past_mode: int, remark: str
) -> tuple[ParamRecipe, ...]:
    """Return the 2 recipes of a periodic density: the interval before the mode at 0, and past it.

    The root lies on the falling flank.

    Args:
        shape_axis: The axis of the formula's shape parameter.
        n_tuples_before_mode: The number of tuples of the recipe with the interval before the mode.
        n_tuples_past_mode: The number of tuples of the recipe with the interval past the mode.
        remark: The closing sentence of both recipes' summaries, such as on the difficulty of their test problems.
    """
    r_axis = ParamAxis("r", *LOG10_RANGE_OF_R_PERIODIC, LOG10_STEP, ParamNotation.POW10)
    d2_axis = ParamAxis("d2", *LOG10_RANGE_OF_D2_PERIODIC, LOG10_STEP, ParamNotation.POW10)
    recipes = []
    for d1_range, n_tuples, start_flank_text in (
        (LOG10_RANGE_OF_D1_BEFORE_MODE, n_tuples_before_mode, "falling flank, at or after the density's peak"),
        (LOG10_RANGE_OF_D1_PAST_MODE, n_tuples_past_mode, "rising flank, so it also holds the density's peak"),
    ):
        d1_axis = ParamAxis("d1", *d1_range, LOG10_STEP, ParamNotation.POW10)
        recipes.append(
            ParamProductGrid(
                axes=(shape_axis, r_axis, d1_axis, d2_axis),
                n_tuples=n_tuples,
                summary=f"The interval starts on the {start_flank_text}. {remark}",
            )
        )
    return tuple(recipes)
