"""This module holds what the densities with whole-line support share: their recipes, and texts of their presentation.

The recipes put the root left or right of the density's origin ``x = 0``, with the bounds ``d1`` and ``d2`` times
``|r|`` from the root, and split where the bound on the origin's side lies on the origin, that is, where the distance
toward the origin is 1:

- **root left of the origin, interval before it:** ``r < 0``, ``d2 <= 1``;
- **root left of the origin, interval past it:** ``r < 0``, ``d2 > 1``;
- **root right of the origin, interval before it:** ``r > 0``, ``d1 <= 1``;
- **root right of the origin, interval past it:** ``r > 0``, ``d1 > 1``.

Where the mode lies at the origin, the root's side of the origin is also its flank. Where the mode lies right of the
origin, a root left of the origin lies on the left flank, and a root right of it lies on either flank.

The split lets a formula give more tuples to 1 of the 2 cases; past the origin, an interval also holds the 2nd root
more often, and validation rejects it.
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# This is the presentation note of every symmetric density.
SYMMETRIC_DENSITY_NOTE = (
    "A symmetric density takes the root on its left flank only: the right flank gives the mirror images of the same "
    "test problems."
)

# These are the closing sentences of a recipe's summary that several densities share.
HARDER_FURTHER_OUT_REMARK = "Test problems get harder further out in the tail."
HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK = "Test problems get harder further out in the left tail."
HARDER_FURTHER_OUT_IN_RIGHT_TAIL_REMARK = "Test problems get harder further out in the right tail."
HARDER_FURTHER_INTO_TAIL_REMARK = "Test problems get harder as the interval extends further into the tail."
MODE_RIGHT_OF_ORIGIN_REMARK = "The mode also lies right of the origin, so the root can lie on either flank."

# These are the steps of the recipes' logarithmic axes. ``r`` steps finer than the others, because 1 step of
# `LOG10_STEP` of ``r`` moves the test problems' diversity features by more than the distance between neighboring test
# problems of the catalog.
LOG10_STEP_OF_R = 0.02
LOG10_STEP = 0.05

# These are the ranges of the base-10 exponents of the distances from the root to the bounds:
# - away from the origin;
# - toward the origin, with the interval ending before it;
# - toward the origin, with the interval extending past it.
# A distance of 1 toward the origin puts the bound on the origin.
LOG10_RANGE_AWAY_FROM_ORIGIN = (-2.0, 2.0)
LOG10_RANGE_TOWARD_ORIGIN_BEFORE = (-2.0, 0.0)
LOG10_RANGE_TOWARD_ORIGIN_PAST = (0.05, 1.0)


def whole_line_recipes(
    *,
    shape_axes: tuple[ParamAxis, ...] = (),
    n_tuples_left: tuple[int, int],
    n_tuples_right: tuple[int, int] | None = None,
    highest_log10_r_left_of_origin: float = 2.0,
    is_mode_at_origin: bool = True,
    remarks: tuple[str, ...],
) -> tuple[ParamRecipe, ...]:
    """Return the recipes of a density with whole-line support: per side, the interval before and past the origin.

    Args:
        shape_axes: The axes of the formula's shape parameters, which every recipe sweeps first.
        n_tuples_left: The numbers of tuples of the 2 recipes with the root left of the origin: the interval before and
            past the origin.
        n_tuples_right: The same with the root right of the origin, or None for a symmetric density, which takes the
            root left of it only.
        highest_log10_r_left_of_origin: The exponent of the largest ``|r|`` left of the origin, below 2 for a density
            whose level ``p(r)`` falls below ``2^-1000`` before ``|r| = 10^2``.
        is_mode_at_origin: Whether the density's mode lies at the origin. If so, the recipes' summaries name the flank
            of the root, otherwise its side of the origin.
        remarks: The closing sentence of each recipe's summary, such as on the difficulty of its test problems, in the
            order of the recipes.
    """
    sides = [("left", highest_log10_r_left_of_origin, ParamNotation.NEG_POW10, "d1", "d2", n_tuples_left)]
    if n_tuples_right is not None:
        sides.append(("right", 2.0, ParamNotation.POW10, "d2", "d1", n_tuples_right))
    recipes: list[ParamRecipe] = []
    for side, highest_log10_r, r_notation, away_name, toward_name, n_tuples in sides:
        r_axis = ParamAxis("r", -1.0, highest_log10_r, LOG10_STEP_OF_R, r_notation)
        for toward_range, n, reaches in (
            (LOG10_RANGE_TOWARD_ORIGIN_BEFORE, n_tuples[0], "does not reach"),
            (LOG10_RANGE_TOWARD_ORIGIN_PAST, n_tuples[1], "reaches"),
        ):
            if is_mode_at_origin:
                summary_start = f"The root lies on the {side} flank, and the interval {reaches} past the mode."
            else:
                summary_start = f"The root lies {side} of the density's origin, and the interval {reaches} past it."
            distance_axes = {
                away_name: ParamAxis(away_name, *LOG10_RANGE_AWAY_FROM_ORIGIN, LOG10_STEP, ParamNotation.POW10),
                toward_name: ParamAxis(toward_name, *toward_range, LOG10_STEP, ParamNotation.POW10),
            }
            recipes.append(
                ParamSubsetGrid(
                    axes=(*shape_axes, r_axis, distance_axes["d1"], distance_axes["d2"]),
                    n_tuples=n,
                    summary=f"{summary_start} {remarks[len(recipes)]}",
                )
            )
    return tuple(recipes)
