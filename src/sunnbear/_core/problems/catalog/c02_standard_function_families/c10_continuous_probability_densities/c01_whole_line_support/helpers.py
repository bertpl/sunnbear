"""This module holds the shared recipes and presentation texts of the densities with whole-line support.

The recipes put the root left or right of the density's origin ``x = 0``. The bounds lie at the distances ``d1`` and
``d2`` from the root, as multiples of ``|r|``, so a distance of 1 toward the origin puts the bound on the origin. On
each side, 1 recipe holds the intervals up to that distance, and another holds the longer ones:

- **root left of the origin, interval before it:** ``r < 0``, ``d2 <= 1``;
- **root left of the origin, interval past it:** ``r < 0``, ``d2 > 1``;
- **root right of the origin, interval before it:** ``r > 0``, ``d1 <= 1``;
- **root right of the origin, interval past it:** ``r > 0``, ``d1 > 1``.

Where the mode lies at the origin, the root's side of the origin is also its flank. Where the mode lies right of the
origin, a root left of the origin lies on the left flank, and a root right of it lies on either flank.

The split lets a formula give more tuples to 1 of the 2 cases; past the origin, an interval also holds the 2nd root
more often, and validation rejects it.
"""

from dataclasses import dataclass

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# This is the presentation note of every symmetric density.
SYMMETRIC_DENSITY_NOTE = (
    "A symmetric density takes the root on its left flank only: the right flank gives the mirror images of the same "
    "test problems."
)

# These are shared closing sentences of the densities' recipe summaries.
HARDER_FURTHER_OUT_REMARK = "Test problems get harder further out in the tail."
HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK = "Test problems get harder further out in the left tail."
HARDER_FURTHER_OUT_IN_RIGHT_TAIL_REMARK = "Test problems get harder further out in the right tail."
HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK = (
    "Test problems get harder as the interval extends further into the tail."
)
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


# ==================================================================================================
#  WholeLineSideSpec
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class WholeLineSideSpec:
    """`WholeLineSideSpec` holds a density's settings for its 2 recipes with the root on 1 side of the origin.

    Attributes:
        n_tuples: The numbers of tuples of the 2 recipes: the interval before and past the origin.
        remarks: The closing sentences of the 2 recipes' summaries, such as on the difficulty of their test problems,
            in the same order.
        highest_log10_r: The exponent of the largest ``|r|``, below 2 for a density whose level ``p(r)`` falls below
            ``2^-1000`` before ``|r| = 10^2``.
    """

    n_tuples: tuple[int, int]
    remarks: tuple[str, str]
    highest_log10_r: float = 2.0


# ==================================================================================================
#  whole_line_recipes
# ==================================================================================================
def whole_line_recipes(
    *,
    shape_axes: tuple[ParamAxis, ...] = (),
    left: WholeLineSideSpec,
    right: WholeLineSideSpec | None = None,
    is_mode_at_origin: bool = True,
) -> tuple[ParamRecipe, ...]:
    """Return the recipes of a density with whole-line support: per side, the interval before and past the origin.

    Args:
        shape_axes: The axes of the formula's shape parameters, which every recipe sweeps first.
        left: The settings of the 2 recipes with the root left of the origin.
        right: The settings of the 2 recipes with the root right of the origin, or None for a symmetric density, which
            takes the root left of it only.
        is_mode_at_origin: Whether the density's mode lies at the origin. If so, the recipes' summaries name the flank
            of the root, otherwise its side of the origin.
    """
    sides = [("left", left, ParamNotation.NEG_POW10, "d1", "d2")]
    if right is not None:
        sides.append(("right", right, ParamNotation.POW10, "d2", "d1"))
    recipes: list[ParamRecipe] = []
    for side, spec, r_notation, away_name, toward_name in sides:
        r_axis = ParamAxis("r", -1.0, spec.highest_log10_r, LOG10_STEP_OF_R, r_notation)
        for toward_range, n_tuples, remark, reach_verb in (
            (LOG10_RANGE_TOWARD_ORIGIN_BEFORE, spec.n_tuples[0], spec.remarks[0], "does not reach"),
            (LOG10_RANGE_TOWARD_ORIGIN_PAST, spec.n_tuples[1], spec.remarks[1], "reaches"),
        ):
            if is_mode_at_origin:
                summary_start = f"The root lies on the {side} flank, and the interval {reach_verb} past the mode."
            else:
                summary_start = f"The root lies {side} of the density's origin, and the interval {reach_verb} past it."
            distance_axes = {
                away_name: ParamAxis(away_name, *LOG10_RANGE_AWAY_FROM_ORIGIN, LOG10_STEP, ParamNotation.POW10),
                toward_name: ParamAxis(toward_name, *toward_range, LOG10_STEP, ParamNotation.POW10),
            }
            recipes.append(
                ParamSubsetGrid(
                    axes=(*shape_axes, r_axis, distance_axes["d1"], distance_axes["d2"]),
                    n_tuples=n_tuples,
                    summary=f"{summary_start} {remark}",
                )
            )
    return tuple(recipes)
