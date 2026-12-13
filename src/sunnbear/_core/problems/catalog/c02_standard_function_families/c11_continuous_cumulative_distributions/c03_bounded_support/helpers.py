"""This module holds what the CDFs with bounded support share: their recipes and a note on the circle.

The family holds 2 kinds of distributions, whose recipes differ:

- **A distribution whose support runs from ``0`` to an upper end** takes its root and interval as its density's
  formula of category 2.10 does: ``0 < r < upper end``, the lower bound ``d1*r`` below the root and the upper bound
  ``d2*(upper end - r)`` above it, so a distance of 1 puts the bound on the support's end.

  `TwoEndedRecipeKind.recipe` builds its recipes, of 3 kinds, each aimed at its own range of the empirical difficulty
  index (EDI):

  - **body:** ``r`` over the range of the bulk of the distribution, on an interval narrower than 1/10 of the root's
    distances to the support's ends; the shape moves the bulk, so for some shapes the root lies in a tail;
  - **tail:** the root next to the lower end, where the CDF is close to 0, on intervals that reach up to the support's
    ends: ``f`` is flat on 1 side of the root and curved on the other;
  - **step:** a concentrated distribution, with the interval over much of the support, so that the CDF looks like a
    step over it: flat on both sides, with a rise much narrower than the interval.

  These CDFs have no near-linear recipe: that recipe puts the root close to 0, and here 0 is the support's lower end,
  not an inflection point of the CDF.

- **A distribution on the circle** is not continued periodically: its CDF runs from 0 at ``-pi`` to 1 at ``pi``, and
  its median and inflection point lie at 0. Its root lies left of the median, ``-pi < r < 0``, with the interval
  ``[r - d1*|r|, r + d2*|r|]`` inside ``[-pi, pi]``.

  `circle_recipes` builds its recipes, of 4 kinds:

  - **near-linear:** the root close to the median, on an interval about as wide as ``|r|``, where the CDF is nearly
    straight; the recipe's summary gives where ``|r|`` starts and why;
  - **body:** the root within 1 of the median, on an interval up to about as wide as ``|r|``;
  - **tail:** the root in the left tail, ``|r| > 1``, on intervals that reach toward ``-pi`` and past the median;
  - **step:** a concentrated distribution, the root close to the median, on an interval many times wider than ``|r|``
    on both sides.

  The recipes of each kind take their own ranges of the shape parameter or of ``r``, so they share no tuple.
"""

from dataclasses import dataclass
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
    def summary_start(self) -> str:
        """Return the 1st words of a recipe's summary, which describe its kind."""
        if self is TwoEndedRecipeKind.BODY:
            return (
                r"Body: $\param{r}$ over the range of the bulk of the distribution, which the shape moves, so that the "
                r"root lies in the bulk or in a tail, on an interval narrower than 1/10 of the root's distances to the "
                r"support's ends"
            )
        elif self is TwoEndedRecipeKind.TAIL:
            return (
                r"Tail: the root next to the support's lower end, where the CDF is close to 0, on intervals that reach "
                r"up to the support's ends"
            )
        else:
            return (
                r"Step: a concentrated distribution, with the interval over much of the support, over which the CDF "
                r"looks like a step"
            )

    def recipe(
        self, *, shape_axes: tuple[ParamAxis, ...], r_axis: ParamAxis, n_tuples: int, reason: str = ""
    ) -> ParamRecipe:
        """Return a recipe of this kind; the kind sets the axes of ``d1`` and ``d2``.

        Args:
            shape_axes: The axes of the formula's shape parameters.
            r_axis: The axis of ``r``.
            n_tuples: The number of tuples.
            reason: A sentence on the recipe's shape parameters or its ``r``, appended to its summary, or "" for none.
        """
        axes = (*shape_axes, r_axis, *self.distance_axes)
        summary = f"{self.summary_start}: {_swept_params_latex(axes)}"
        if reason:
            summary += " " + reason
        return ParamSubsetGrid(axes=axes, n_tuples=n_tuples, summary=summary)


# ==================================================================================================
#  Distributions on the circle
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class CircleRecipeTupleCounts:
    """`CircleRecipeTupleCounts` holds the numbers of tuples of the 4 recipes of a CDF on the circle."""

    near_linear: int
    body: int
    tail: int
    step: int


def circle_recipes(
    *, shape_axis: ParamAxis, concentrated_shape_axis: ParamAxis, tuple_counts: CircleRecipeTupleCounts
) -> tuple[ParamRecipe, ...]:
    """Return the 4 recipes of a CDF on the circle, as the module docstring describes, with the root left of 0.

    Args:
        shape_axis: The axis of the shape parameter of the near-linear, body and tail recipes.
        concentrated_shape_axis: The axis of the shape parameter of the step recipe, over shapes that concentrate the
            distribution more than any value of `shape_axis`.
        tuple_counts: The numbers of tuples of the 4 recipes.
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
    shape_latex = rf"$\param{{{shape_axis.param_name}}}$"
    return (
        ParamSubsetGrid(
            axes=(shape_axis, *near_linear_axes),
            n_tuples=tuple_counts.near_linear,
            summary=(
                r"Near-linear: the root left of the median and close to it, $|\param{r}| < 10^{-2}$, on an interval "
                r"about as wide as $|\param{r}|$; $|\param{r}|$ starts at $10^{-6}$, because closer to the median, "
                r"validation rejects most test problems as straight in float64, or their c-range as too narrow: "
                + _swept_params_latex((shape_axis, *near_linear_axes))
            ),
        ),
        ParamSubsetGrid(
            axes=(shape_axis, *body_axes),
            n_tuples=tuple_counts.body,
            summary=(
                r"Body: the root left of the median, within 1 of it, on an interval up to about as wide as "
                r"$|\param{r}|$: " + _swept_params_latex((shape_axis, *body_axes))
            ),
        ),
        ParamSubsetGrid(
            axes=(shape_axis, *tail_axes),
            n_tuples=tuple_counts.tail,
            summary=(
                r"Tail: the root in the left tail, $|\param{r}| > 1$, on intervals that reach toward $-\pi$ and past "
                r"the median: " + _swept_params_latex((shape_axis, *tail_axes))
            ),
        ),
        ParamSubsetGrid(
            axes=(concentrated_shape_axis, *step_axes),
            n_tuples=tuple_counts.step,
            summary=(
                rf"Step: a concentrated distribution, with {shape_latex} past the range of the other recipes, the root "
                r"within $10^{-1.5}$ of the median, on an interval up to $10^{3.5}$ times wider than $|\param{r}|$ on "
                r"both sides, over which the CDF looks like a step: "
                + _swept_params_latex((concentrated_shape_axis, *step_axes))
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


def _swept_params_latex(axes: tuple[ParamAxis, ...]) -> str:
    """Return the LaTeX list of the parameters of `axes` with more than 1 value, the last after "and", and a period."""
    names = [axis.param_name for axis in axes if len(axis.values()) > 1]
    return ", ".join(rf"$\param{{{name}}}$" for name in names[:-1]) + rf" and $\param{{{names[-1]}}}$."
