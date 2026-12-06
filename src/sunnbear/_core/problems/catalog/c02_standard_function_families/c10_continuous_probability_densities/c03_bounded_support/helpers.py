"""This module holds what the densities with bounded support share: their interval, parameters, texts and recipes.

The densities with 2 support ends, from 0 to an upper end, take the root at ``0 < r < upper end``, the lower bound
``d1`` times ``r`` below the root and the upper bound ``d2`` times ``upper end - r`` above it, so a distance of 1 puts
a bound on that end. The periodic densities have no ends: their bounds lie ``d1`` and ``d2`` times ``r`` from the root,
as on the whole line, with the mode at 0.
"""

import math

from sunnbear._core.problems.core import FormulaParam, ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# These are the parameters of a density with 2 support ends, whose interval is `interval_in_bounded_support`; they
# follow its shape parameters.
ROOT_AND_DISTANCE_PARAMS_IN_BOUNDED_SUPPORT = (
    FormulaParam(
        "r",
        latex_symbol="r",
        meaning=r"The location of the root on the density's own x-axis, at $\c = 0$, inside the "
        r"support.",
    ),
    FormulaParam(
        "d1",
        latex_symbol="d_1",
        meaning=r"The distance from the root to the lower bound, as a multiple of $\param{r}$, the root's distance to "
        r"the support's lower end.",
    ),
    FormulaParam(
        "d2",
        latex_symbol="d_2",
        meaning=r"The distance from the root to the upper bound, as a multiple of the root's distance to the support's "
        r"upper end.",
    ),
)

# This is the condition of every periodic density that `DENSITY_PARAM_CONDITIONS` does not hold.
PERIODIC_PARAM_CONDITION = r"the interval spans less than 1 period, $(\param{d1} + \param{d2}) \param{r} < 2 \pi$"

# These are the steps of the recipes' logarithmic axes.
LOG10_STEP = 0.05

# These are the ranges of the base-10 exponents of the distances from the root to the bounds of a density with 2
# support ends:
# - of d2, to the upper bound; its last value, 1, puts the bound on the upper end;
# - of d1, to a lower bound inside the support; this range ends 1 step before d1 = 1, which puts the bound on the lower
#   end.
LOG10_RANGE_OF_D2 = (-2.0, 0.0)
LOG10_RANGE_OF_D1_INSIDE = (-2.0, -0.05)

# These are the ranges of the periodic densities' exponents, with the root on the falling flank, r > 0:
# - of r, up to 10^0.45, just below pi;
# - of d2, to the upper bound;
# - of d1 before the mode, whose last value, 1, puts the lower bound on the mode;
# - of d1 past the mode, up to 2, where the lower bound reaches the 2nd root at -r.
LOG10_RANGE_OF_R_PERIODIC = (-2.0, 0.45)
LOG10_RANGE_OF_D2_PERIODIC = (-2.0, 2.0)
LOG10_RANGE_OF_D1_BEFORE_MODE = (-2.0, 0.0)
LOG10_RANGE_OF_D1_PAST_MODE = (0.05, 0.3)


def interval_in_bounded_support(r: float, d1: float, d2: float, upper_end: float) -> tuple[float, float]:
    """Return the interval ``[r - d1*r, r + d2*(upper_end - r)]``.

    A distance of 1 puts the bound exactly on its end of the support: ``r - r`` is 0, and ``d2 = 1`` returns
    `upper_end` itself, which ``r + (upper_end - r)`` would miss by a rounding.
    """
    if d2 == 1.0:
        return (r - d1 * r, upper_end)
    else:
        return (r - d1 * r, r + d2 * (upper_end - r))


def interval_in_bounded_support_latex(upper_end_latex: str) -> str:
    """Return the LaTeX of the interval of `interval_in_bounded_support`, for the upper end in `upper_end_latex`."""
    return rf"[\param{{r}} - \param{{d1}} \param{{r}}, \param{{r}} + \param{{d2}} ({upper_end_latex} - \param{{r}})]"


def bounded_position_latex(upper_end_latex: str) -> str:
    """Return the LaTeX of ``y``, the position of ``x`` on the density's own axis, for a support from 0 to an end.

    `upper_end_latex` is the upper end's LaTeX. ``x`` is stretched about 0 for ``c > 0`` and about the upper end for
    ``c <= 0``, as `domain_aware_position_and_offsets` computes it.
    """
    e = upper_end_latex
    return (
        r"\begin{cases} \frac{\param{r}}{\param{r} + \c} \x & \text{for}\: \c > 0 \\ "
        rf"{e} - \frac{{{e} - \param{{r}}}}{{{e} - \param{{r}} - \c}} ({e} - \x) & \text{{for}}\: \c \le 0 "
        r"\end{cases}"
    )


def bounded_recipe(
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
            end"; the axes follow.
        reason: A sentence on the recipe's ranges or fixed values, appended to its summary, or "" for none.
    """
    if is_bound_at_lower_end:
        d1_axis = ParamAxis("d1", 1.0, 1.0, 1.0)
    else:
        d1_axis = ParamAxis("d1", *LOG10_RANGE_OF_D1_INSIDE, LOG10_STEP, ParamNotation.POW10)
    axes = (*shape_axes, r_axis, d1_axis, ParamAxis("d2", *LOG10_RANGE_OF_D2, LOG10_STEP, ParamNotation.POW10))
    swept = [axis.param_name for axis in axes if len(axis.values()) > 1]
    swept_latex = ", ".join(rf"$\param{{{name}}}$" for name in swept[:-1]) + rf" and $\param{{{swept[-1]}}}$"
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


# The periodic densities' period.
PERIOD = 2.0 * math.pi
