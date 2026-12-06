"""This module holds what the densities with whole-line support share: their recipes and a note.

The recipes put the root on a flank, with the bounds ``d1`` and ``d2`` times ``|r|`` from the root, and split where
the bound on the origin's side lies on the density's origin ``x = 0``, that is, where the distance toward the origin
is 1:

- **left flank, before the origin:** ``r < 0``, ``d2 <= 1``;
- **left flank, past the origin:** ``r < 0``, ``d2 > 1``;
- **right flank, before the origin:** ``r > 0``, ``d1 <= 1``;
- **right flank, past the origin:** ``r > 0``, ``d1 > 1``.

The split lets a formula give more tuples to 1 of the 2 cases; past the origin, an interval also holds the 2nd root
more often, and validation rejects it.
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# This is the presentation note of every symmetric density.
SYMMETRIC_DENSITY_NOTE = (
    "A symmetric density takes the root on its left flank only: the right flank gives the mirror images of the same "
    "test problems."
)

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
    highest_log10_r_on_left_flank: float = 2.0,
    origin_name: str = "the mode",
) -> tuple[ParamRecipe, ...]:
    """Return the recipes of a density with whole-line support: per flank, the interval before and past the origin.

    Args:
        shape_axes: The axes of the formula's shape parameters, which every recipe sweeps first.
        n_tuples_left: The numbers of tuples of the 2 recipes with the root on the left flank: before and past the
            origin.
        n_tuples_right: The same for the right flank, or None for a symmetric density, which takes the left flank only.
        highest_log10_r_on_left_flank: The exponent of the largest ``|r|`` on the left flank, below 2 for a density
            whose level ``p(r)`` falls below ``2^-1000`` before ``|r| = 10^2``.
        origin_name: The name of the origin ``x = 0`` in the recipes' summaries: the default "the mode" for a density
            whose mode lies at 0, "the origin" otherwise.
    """
    shape_text = "".join(rf"$\param{{{axis.param_name}}}$, " for axis in shape_axes)
    flanks = [("left", highest_log10_r_on_left_flank, ParamNotation.NEG_POW10, "d1", "d2", n_tuples_left)]
    if n_tuples_right is not None:
        flanks.append(("right", 2.0, ParamNotation.POW10, "d2", "d1", n_tuples_right))
    recipes: list[ParamRecipe] = []
    for flank, highest_log10_r, r_notation, away_name, toward_name, n_tuples in flanks:
        r_axis = ParamAxis("r", -1.0, highest_log10_r, LOG10_STEP_OF_R, r_notation)
        for toward_range, n, case, condition in (
            (LOG10_RANGE_TOWARD_ORIGIN_BEFORE, n_tuples[0], "before", r"\le 1"),
            (LOG10_RANGE_TOWARD_ORIGIN_PAST, n_tuples[1], "past", "> 1"),
        ):
            distance_axes = {
                away_name: ParamAxis(away_name, *LOG10_RANGE_AWAY_FROM_ORIGIN, LOG10_STEP, ParamNotation.POW10),
                toward_name: ParamAxis(toward_name, *toward_range, LOG10_STEP, ParamNotation.POW10),
            }
            recipes.append(
                ParamSubsetGrid(
                    axes=(*shape_axes, r_axis, distance_axes["d1"], distance_axes["d2"]),
                    n_tuples=n,
                    summary=(
                        rf"The root on the {flank} flank and the interval {case} {origin_name}, "
                        rf"$\param{{{toward_name}}} {condition}$: {shape_text}$\param{{r}}$, $\param{{d1}}$ and "
                        rf"$\param{{d2}}$."
                    ),
                )
            )
    return tuple(recipes)
