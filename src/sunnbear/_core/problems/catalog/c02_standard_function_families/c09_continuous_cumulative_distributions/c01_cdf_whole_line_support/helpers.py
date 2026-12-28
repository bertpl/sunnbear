"""This module holds the shared recipes of the CDFs with whole-line support, and a note on symmetric distributions.

The recipes put the root on 1 side of the origin ``x = 0``. The bounds lie ``d1*|r|`` and ``d2*|r|`` from the root. The
recipes come in 4 kinds per side, by their target empirical difficulty index (EDI):

- **near-linear:** the root close to the origin, ``|r| < 10^-2``, on an interval about as wide as ``|r|``. Where the
  origin is the CDF's inflection point, the CDF is nearly straight near the origin, and the EDI is the lowest. The ``r``
  axis starts at ``|r| = 10^-6``: closer to 0, validation rejects the function as straight in float64, or its c-range as
  too narrow.
- **body:** the root within 1 of the origin, on an interval up to about as wide as ``|r|``.
- **tail:** the root further out, ``|r| > 1``, where the CDF is close to 0 or 1, except where the distribution's tails
  are very heavy. The interval reaches up to ``10^HIGHEST_LOG10_DISTANCE_ALONG_TAIL`` times ``|r|`` from the root, away
  from the origin. On a wide interval, ``f`` is usually flat on 1 side of the root and curved on the other.
- **step:** the root within 1 of the origin, on an interval that reaches up to ``10^HIGHEST_LOG10_DISTANCE_ALONG_TAIL``
  times ``|r|`` on both sides. Over the widest intervals, the CDF looks like a step, except where the distribution's
  tails are very heavy: flat on both sides, with a rise much narrower than the interval.

  An interpolating solver lands on a plateau, and each evaluation shrinks the interval about as much as 1 step of
  bisection, until the interval shrinks to the rise. The EDI therefore grows with the logarithm of the ratio of the
  interval's width to the rise's width.

The ``r`` axes of the 4 kinds share no value where their distance axes overlap, so the recipes share no tuple.
"""

from dataclasses import dataclass

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    HIGHEST_LOG10_DISTANCE_ALONG_TAIL,
    LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK,
)
from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# This is the presentation note of every symmetric distribution.
SYMMETRIC_DISTRIBUTION_NOTE = (
    "The recipes of a symmetric distribution put the root left of its median only: a root right of the median gives "
    "the mirror images of the same test problems."
)

# These are the step recipe's sentences on the interval where the distribution's shapes include very heavy tails.
HEAVY_TAILS_STEP_REMARK = (
    "The interval ranges from narrow to so wide that all but the heaviest-tailed CDFs look like a step. Wider "
    "intervals are harder."
)

# These are the steps of the recipes' logarithmic axes. A `ParamSubsetGrid` needs more tuples than its longest axis has
# values (`ParamSubsetGrid.n_tuples` gives the limit), so the axes that span 3 decades or more step by
# `LOG10_STEP_OF_WIDE_AXES`, and the distances that reach along a tail step by `LOG10_STEP_OF_DISTANCES_ALONG_TAIL`.
LOG10_STEP = 0.05
LOG10_STEP_OF_WIDE_AXES = 0.1
LOG10_STEP_OF_DISTANCES_ALONG_TAIL = 0.2

# These are the ranges of the base-10 exponents of |r| and of the distances, per kind of recipe. The near-linear
# recipe's |r| ends 1 step below the body's start, so that the 2 recipes, whose distance ranges overlap, share no tuple.
LOG10_RANGE_OF_R_NEAR_LINEAR = (-6.0, -2.1)
LOG10_RANGE_OF_DISTANCES_NEAR_LINEAR = (-0.5, 0.5)
LOG10_RANGE_OF_R_BODY_AND_STEP = (-2.0, 0.0)
LOG10_RANGE_OF_DISTANCES_BODY = (-2.0, 0.0)
LOG10_RANGE_OF_DISTANCES_STEP = (0.2, HIGHEST_LOG10_DISTANCE_ALONG_TAIL)
LOWEST_LOG10_R_OF_TAIL = 0.05
LOG10_RANGE_OF_DISTANCE_AWAY_FROM_ORIGIN_TAIL = (-2.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL)
LOG10_RANGE_OF_DISTANCE_TOWARD_ORIGIN_TAIL = (-2.0, 1.0)


@dataclass(frozen=True, kw_only=True)
class WholeLineRecipeTupleCounts:
    """`WholeLineRecipeTupleCounts` holds the numbers of tuples of the 4 recipes on 1 side of the origin."""

    near_linear: int
    body: int
    tail: int
    step: int


@dataclass(frozen=True, kw_only=True)
class WholeLineRecipeRemarks:
    """`WholeLineRecipeRemarks` holds the replaceable texts of the 4 recipes' summaries on 1 side of the origin.

    Each of them is made of complete sentences, except `root_position_text_of_tail`.

    Attributes:
        near_linear: The sentences on the interval and the CDF over it, which follow the one on the root's position.
        body: The same for the body recipe.
        tail: The sentence on the difficulty.
        step: The sentences on the interval, the CDF over it and the difficulty.
        root_position_text_of_tail: The text between "The root lies" and ", where the CDF is nearly flat." in the tail
            recipe's summary, or None for a root even further from the origin than the body recipe's.
    """

    near_linear: str = "The interval is so narrow that the CDF is nearly straight."
    body: str = "Over the interval, the CDF ranges from nearly straight to clearly curved."
    tail: str = "Test problems get harder further out."
    step: str = "The interval ranges from narrow to so wide that the CDF looks like a step. Wider intervals are harder."
    root_position_text_of_tail: str | None = None


@dataclass(frozen=True, kw_only=True)
class WholeLineSideSpec:
    """`WholeLineSideSpec` holds a CDF's settings for its 4 recipes with the root on 1 side of the origin.

    Attributes:
        tuple_counts: The numbers of tuples of the 4 recipes.
        highest_log10_r_of_tail: The exponent of the largest ``|r|`` of the tail recipe. A distribution whose density at
            the root falls below ``2^-1000`` at a smaller ``|r|`` than the default passes a lower value.
        remarks: The replaceable texts of the 4 recipes' summaries.
    """

    tuple_counts: WholeLineRecipeTupleCounts
    highest_log10_r_of_tail: float = 1.5
    remarks: WholeLineRecipeRemarks = WholeLineRecipeRemarks()


def whole_line_recipes(
    *,
    shape_axes: tuple[ParamAxis, ...] = (),
    shape_axes_next_to_origin: tuple[ParamAxis, ...] | None = None,
    left: WholeLineSideSpec,
    right: WholeLineSideSpec | None = None,
    origin_name: str = "the median",
) -> tuple[ParamRecipe, ...]:
    """Return the recipes of a CDF with whole-line support: per side of the origin, the 4 kinds of the module docstring.

    Args:
        shape_axes: The axes of the formula's shape parameters, which every recipe sweeps first.
        shape_axes_next_to_origin: The axes of the shape parameters that the near-linear and body recipes sweep in place
            of `shape_axes`, or None for `shape_axes`. A formula passes narrower axes where a shape parameter makes the
            CDF exactly straight in float64 next to the origin, as a flat-topped density does: validation rejects
            the test problems on that straight stretch as straight.
        left: The settings of the 4 recipes with the root left of the origin.
        right: The settings of the 4 recipes with the root right of the origin, or None for a symmetric distribution,
            which takes the left side only.
        origin_name: The name of the origin ``x = 0`` in the recipes' summaries: the default "the median" for a
            distribution whose median lies at 0, "the origin" otherwise.
    """
    if shape_axes_next_to_origin is None:
        shape_axes_next_to_origin = shape_axes
    sides = [("left", left, ParamNotation.NEG_POW10, "d1", "d2")]
    if right is not None:
        sides.append(("right", right, ParamNotation.POW10, "d2", "d1"))
    near_linear_distance_axes = _distance_axes(*LOG10_RANGE_OF_DISTANCES_NEAR_LINEAR)
    body_distance_axes = _distance_axes(*LOG10_RANGE_OF_DISTANCES_BODY)
    step_distance_axes = _distance_axes(*LOG10_RANGE_OF_DISTANCES_STEP, log10_step=LOG10_STEP_OF_DISTANCES_ALONG_TAIL)
    recipes: list[ParamRecipe] = []
    for side, spec, r_notation, away_name, toward_name in sides:
        remarks = spec.remarks
        tail_distance_axes = {
            away_name: ParamAxis(
                away_name,
                *LOG10_RANGE_OF_DISTANCE_AWAY_FROM_ORIGIN_TAIL,
                LOG10_STEP_OF_DISTANCES_ALONG_TAIL,
                ParamNotation.POW10,
            ),
            toward_name: ParamAxis(
                toward_name, *LOG10_RANGE_OF_DISTANCE_TOWARD_ORIGIN_TAIL, LOG10_STEP_OF_WIDE_AXES, ParamNotation.POW10
            ),
        }
        near_linear_r_axis = ParamAxis("r", *LOG10_RANGE_OF_R_NEAR_LINEAR, LOG10_STEP_OF_WIDE_AXES, r_notation)
        body_and_step_r_axis = ParamAxis("r", *LOG10_RANGE_OF_R_BODY_AND_STEP, LOG10_STEP, r_notation)
        tail_r_axis = ParamAxis("r", LOWEST_LOG10_R_OF_TAIL, spec.highest_log10_r_of_tail, LOG10_STEP, r_notation)
        if remarks.root_position_text_of_tail is None:
            root_position_text_of_tail = f"even further {side} of {origin_name}, up to far out in the {side} tail"
        else:
            root_position_text_of_tail = remarks.root_position_text_of_tail
        recipes += [
            ParamSubsetGrid(
                axes=(*shape_axes_next_to_origin, near_linear_r_axis, *near_linear_distance_axes),
                n_tuples=spec.tuple_counts.near_linear,
                summary=f"The root lies just {side} of {origin_name}. {remarks.near_linear}",
            ),
            ParamSubsetGrid(
                axes=(*shape_axes_next_to_origin, body_and_step_r_axis, *body_distance_axes),
                n_tuples=spec.tuple_counts.body,
                summary=f"The root lies further {side} of {origin_name}. {remarks.body}",
            ),
            ParamSubsetGrid(
                axes=(*shape_axes, tail_r_axis, tail_distance_axes["d1"], tail_distance_axes["d2"]),
                n_tuples=spec.tuple_counts.tail,
                summary=f"The root lies {root_position_text_of_tail}, where the CDF is nearly flat. {remarks.tail} "
                f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}",
            ),
            ParamSubsetGrid(
                axes=(*shape_axes, body_and_step_r_axis, *step_distance_axes),
                n_tuples=spec.tuple_counts.step,
                summary=(
                    f"The root lies {side} of {origin_name}. {remarks.step} {LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
        ]
    return tuple(recipes)


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _distance_axes(
    lowest_log10: float, highest_log10: float, *, log10_step: float = LOG10_STEP
) -> tuple[ParamAxis, ParamAxis]:
    """Return the logarithmic axes of ``d1`` and ``d2``, both over the same range of exponents."""
    return (
        ParamAxis("d1", lowest_log10, highest_log10, log10_step, ParamNotation.POW10),
        ParamAxis("d2", lowest_log10, highest_log10, log10_step, ParamNotation.POW10),
    )
