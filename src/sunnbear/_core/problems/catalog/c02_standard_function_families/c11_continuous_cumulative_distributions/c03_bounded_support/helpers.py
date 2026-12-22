"""This module holds what the CDFs with bounded support share: their recipes and a note on the circle.

The family holds 2 kinds of distributions, whose recipes differ:

- **A distribution whose support runs from ``0`` to an upper end** takes its root and interval as its density's
  formula of category 2.10 does: ``0 < r < upper end``, the lower bound ``d1*r`` below the root and the upper bound
  ``d2*(upper end - r)`` above it, so a distance of 1 puts the bound on the support's end.

  `TwoEndedRecipeKind.recipe` builds its recipes, of 3 kinds, each aimed at its own range of the empirical difficulty
  index (EDI):

  - **body:** ``r`` over the range of the bulk of the distribution, with each bound within 1/10 of the root's distance
    to the support's end on its own side; the shape moves the bulk, so for some shapes the root lies in a tail;
  - **tail:** the root next to the lower end, on intervals from narrow to the whole support. The CDF is close to 0
    there, except for the shapes that put much of the distribution next to the lower end;
  - **step:** a concentrated distribution, with the interval over much of the support. Where the interval holds the
    whole rise, the CDF looks like a step over it: flat on both sides, with a rise much narrower than the interval.

  These CDFs have no near-linear recipe: that recipe puts the root close to 0, and here 0 is the support's lower end,
  not an inflection point of the CDF.

- **A distribution on the circle** is not continued periodically: its CDF runs from 0 at ``-pi`` to 1 at ``pi``, and
  its median and inflection point lie at 0. Its root lies left of the median, ``-pi < r < 0``, with the interval
  ``[r - d1*|r|, r + d2*|r|]`` inside ``[-pi, pi]``.

  `circle_recipes` builds its recipes, of 4 kinds:

  - **near-linear:** the root close to the median, on an interval about as wide as ``|r|``, where the CDF is nearly
    straight unless its rise is about as narrow as the interval. ``|r|`` starts at ``10^-6``: closer to the median,
    validation rejects most test problems as straight in float64, or their c-range as too narrow;
  - **body:** the root within 1 of the median, on an interval up to about as wide as ``|r|``;
  - **tail:** the root in the left tail, ``|r| > 1``, on intervals from narrow to so wide that they reach toward
    ``-pi`` and past the median;
  - **step:** a concentrated distribution, the root close to the median, with each bound between about 1 and
    ``10^3.5`` times ``|r|`` from the root. Over a wide interval, the CDF looks like a step.

  The recipes of each kind take their own ranges of the shape parameter or of ``r``, so they share no tuple.
"""

from enum import Enum

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# This is the presentation note of the distributions on the circle.
CIRCLE_NOTE = (
    r"The distribution lives on the circle, but its CDF is not continued periodically: $\fn{F}$ rises from 0 at "
    r"$-\pi$ to 1 at $\pi$, and $\c$ only shifts it. The recipes put the root left of the median 0; by the density's "
    r"symmetry, a root right of it gives the mirror images of the same test problems."
)

# This is the step of the recipes' logarithmic axes.
LOG10_STEP = 0.05


# ==================================================================================================
#  Distributions with 2 support ends
# ==================================================================================================
class TwoEndedRecipeKind(Enum):
    """A `TwoEndedRecipeKind` is a kind of recipe of a CDF with 2 support ends, as the module docstring describes."""

    BODY = "body"
    TAIL = "tail"
    STEP = "step"

    @property
    def distance_axes(self) -> tuple[ParamAxis, ParamAxis]:
        """Return the logarithmic axes of ``d1`` and ``d2``; a distance of 1 puts the bound on the support's end."""
        if self is TwoEndedRecipeKind.BODY:
            return _distance_axes((-3.0, -1.0), (-3.0, -1.0))
        elif self is TwoEndedRecipeKind.TAIL:
            return _distance_axes((-2.0, 0.0), (-3.0, 0.0))
        else:
            return _distance_axes((-0.5, 0.0), (-0.5, 0.0))

    @property
    def summary(self) -> str:
        """Return the summary of a recipe of this kind."""
        if self is TwoEndedRecipeKind.BODY:
            return (
                "The root lies in the CDF's rise or in a tail. Over the narrow interval, the CDF ranges from nearly "
                "straight to clearly curved."
            )
        elif self is TwoEndedRecipeKind.TAIL:
            return (
                "The root lies close to the support's lower end, on an interval from narrow to the whole support. Test "
                "problems are hardest where the CDF is flattest at the root."
            )
        else:
            return (
                "The CDF rises over a small part of the support, while the interval covers much of it. Test problems "
                "are hardest where the CDF is flattest at the root."
            )

    def recipe(self, *, shape_axes: tuple[ParamAxis, ...], r_axis: ParamAxis, n_tuples: int) -> ParamRecipe:
        """Return a recipe of this kind; the kind sets the axes of ``d1`` and ``d2``.

        Args:
            shape_axes: The axes of the formula's shape parameters.
            r_axis: The axis of ``r``.
            n_tuples: The number of tuples.
        """
        return ParamSubsetGrid(axes=(*shape_axes, r_axis, *self.distance_axes), n_tuples=n_tuples, summary=self.summary)


# ==================================================================================================
#  Distributions on the circle
# ==================================================================================================
def circle_recipes(
    *,
    shape_axis: ParamAxis,
    concentrated_shape_axis: ParamAxis,
    n_tuples_near_linear: int,
    n_tuples_body: int,
    n_tuples_tail: int,
    n_tuples_step: int,
    exception_near_linear: str = "",
    remark_tail: str,
) -> tuple[ParamRecipe, ...]:
    """Return the 4 recipes of a CDF on the circle, as the module docstring describes, with the root left of 0.

    Args:
        shape_axis: The axis of the shape parameter of the near-linear, body and tail recipes.
        concentrated_shape_axis: The axis of the shape parameter of the step recipe, over shapes that concentrate the
            distribution more than any value of `shape_axis`.
        n_tuples_near_linear: The number of tuples of the near-linear recipe.
        n_tuples_body: The number of tuples of the body recipe.
        n_tuples_tail: The number of tuples of the tail recipe.
        n_tuples_step: The number of tuples of the step recipe.
        exception_near_linear: A clause that ends the near-linear recipe's summary, on where the CDF is not nearly
            straight, with its leading comma, or "" for none.
        remark_tail: The closing sentence of the tail recipe's summary, on its difficulty.
    """
    near_linear_axes = (
        ParamAxis("r", -6.0, -2.05, LOG10_STEP, ParamNotation.NEG_POW10),
        *_distance_axes((-0.5, 0.5), (-0.5, 0.5)),
    )
    body_axes = (
        ParamAxis("r", -2.0, 0.0, LOG10_STEP, ParamNotation.NEG_POW10),
        *_distance_axes((-2.0, 0.0), (-2.0, 0.0)),
    )
    # |r| ends at 10^0.45, about 2.8: the lower bound needs room below the root, up to -pi
    tail_axes = (
        ParamAxis("r", 0.05, 0.45, LOG10_STEP, ParamNotation.NEG_POW10),
        *_distance_axes((-2.0, 0.3), (-2.0, 0.5)),
    )
    # |r| ends at 10^-1.5: further from the median, the step recipe's distances put most bounds past -pi or pi
    step_axes = (
        ParamAxis("r", -3.5, -1.5, LOG10_STEP, ParamNotation.NEG_POW10),
        *_distance_axes((0.05, 3.5), (0.05, 3.5)),
    )
    return (
        ParamSubsetGrid(
            axes=(shape_axis, *near_linear_axes),
            n_tuples=n_tuples_near_linear,
            summary=(
                "The root lies just left of the median. The interval is so narrow that the CDF is nearly "
                f"straight{exception_near_linear}."
            ),
        ),
        ParamSubsetGrid(
            axes=(shape_axis, *body_axes),
            n_tuples=n_tuples_body,
            summary=(
                "The root lies further left of the median. Over the interval, the CDF ranges from nearly straight to "
                "clearly curved."
            ),
        ),
        ParamSubsetGrid(
            axes=(shape_axis, *tail_axes),
            n_tuples=n_tuples_tail,
            summary=(
                "The root lies in the left tail. The interval ranges from narrow to so wide that it reaches past the "
                f"median. {remark_tail}"
            ),
        ),
        ParamSubsetGrid(
            axes=(concentrated_shape_axis, *step_axes),
            n_tuples=n_tuples_step,
            summary=(
                "The root lies just left of the median, around which the CDF rises very steeply. The interval ranges "
                "from narrow to so wide that the CDF looks like a step, and wider intervals are harder."
            ),
        ),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _distance_axes(
    log10_range_of_d1: tuple[float, float], log10_range_of_d2: tuple[float, float]
) -> tuple[ParamAxis, ParamAxis]:
    """Return the logarithmic axes of ``d1`` and ``d2`` over the given ranges of exponents."""
    return (
        ParamAxis("d1", *log10_range_of_d1, LOG10_STEP, ParamNotation.POW10),
        ParamAxis("d2", *log10_range_of_d2, LOG10_STEP, ParamNotation.POW10),
    )
