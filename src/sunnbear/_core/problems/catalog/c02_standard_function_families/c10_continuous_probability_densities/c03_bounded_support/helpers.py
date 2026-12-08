"""This module holds the recipes that the densities with bounded support share.

The category's docstring describes the interval of each kind of density.
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# This is the step of the recipes' logarithmic axes.
LOG10_STEP = 0.05

# These are the ranges of the base-10 exponents of the distances from the root to the bounds of a density with 2
# support ends:
# - of d2, to the upper bound; it starts at 10^-6, so that for a root next to the lower end, where upper end - r is
#   about the support's width, the upper bound comes as close to the root as the lower bound does; its last value, 1,
#   puts the bound on the upper end; it steps by 10^0.1, so that its 61 values keep the smallest `n_tuples` that a
#   `ParamSubsetGrid` accepts at or below 100, the fewest tuples of any recipe of these formulas;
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
    summary_start: str,
    reason: str = "",
) -> ParamRecipe:
    """Return a recipe of a density with 2 support ends: the lower bound on the lower end, or inside the support.

    Args:
        shape_axes: The axes of the formula's shape parameters.
        r_axis: The axis of ``r``.
        is_bound_at_lower_end: Whether the lower bound lies on the lower end, ``d1 = 1``, or inside the support.
        n_tuples: The number of tuples.
        summary_start: The summary's 1st words, which name the case, such as "The lower bound on the support's lower
            end"; the names of the swept parameters follow.
        reason: A sentence on the recipe's ranges or fixed values, appended to its summary, or "" for none.
    """
    if is_bound_at_lower_end:
        d1_axis = ParamAxis("d1", 1.0, 1.0, 1.0)
    else:
        d1_axis = ParamAxis("d1", *LOG10_RANGE_OF_D1_INSIDE, LOG10_STEP, ParamNotation.POW10)
    d2_axis = ParamAxis("d2", *LOG10_RANGE_OF_D2_TWO_ENDED, LOG10_STEP_OF_D2_TWO_ENDED, ParamNotation.POW10)
    axes = (*shape_axes, r_axis, d1_axis, d2_axis)
    swept_param_names = [axis.param_name for axis in axes if len(axis.values()) > 1]
    swept_latex = ", ".join(rf"$\param{{{name}}}$" for name in swept_param_names[:-1]) + (
        rf" and $\param{{{swept_param_names[-1]}}}$"
    )
    summary = f"{summary_start}: {swept_latex}."
    if reason:
        summary += " " + reason
    return ParamSubsetGrid(axes=axes, n_tuples=n_tuples, summary=summary)


def periodic_recipes(
    *, shape_axis: ParamAxis, n_tuples_before_mode: int, n_tuples_past_mode: int
) -> tuple[ParamRecipe, ...]:
    """Return the 2 recipes of a periodic density: the interval before the mode at 0, and past it.

    The root lies on the falling flank.

    Args:
        shape_axis: The axis of the formula's shape parameter.
        n_tuples_before_mode: The number of tuples of the recipe with the interval before the mode.
        n_tuples_past_mode: The number of tuples of the recipe with the interval past the mode.
    """
    r_axis = ParamAxis("r", *LOG10_RANGE_OF_R_PERIODIC, LOG10_STEP, ParamNotation.POW10)
    d2_axis = ParamAxis("d2", *LOG10_RANGE_OF_D2_PERIODIC, LOG10_STEP, ParamNotation.POW10)
    recipes = []
    for d1_range, n_tuples, case, condition in (
        (LOG10_RANGE_OF_D1_BEFORE_MODE, n_tuples_before_mode, "before", r"\le 1"),
        (LOG10_RANGE_OF_D1_PAST_MODE, n_tuples_past_mode, "past", "> 1"),
    ):
        d1_axis = ParamAxis("d1", *d1_range, LOG10_STEP, ParamNotation.POW10)
        recipes.append(
            ParamSubsetGrid(
                axes=(shape_axis, r_axis, d1_axis, d2_axis),
                n_tuples=n_tuples,
                summary=(
                    rf"The root on the falling flank and the interval {case} the mode, $\param{{d1}} {condition}$: "
                    rf"$\param{{{shape_axis.param_name}}}$, $\param{{r}}$, $\param{{d1}}$ and $\param{{d2}}$."
                ),
            )
        )
    return tuple(recipes)
