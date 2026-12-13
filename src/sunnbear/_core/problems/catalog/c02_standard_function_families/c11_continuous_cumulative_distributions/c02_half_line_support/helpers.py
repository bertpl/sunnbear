"""This module holds the recipes of the CDFs with half-line support.

The recipes put the root at ``r > 0``, with the bounds ``d1`` and ``d2`` times ``r`` from the root; ``d1`` is at most 1,
so the lower bound lies at or above the support's end 0. The recipes come in 4 kinds, by where the root lies:

- **body:** ``r`` over the range that the CDF's rise covers as the shape varies, on an interval narrower than ``r``:
  over so narrow an interval, the CDF is nearly straight, and the empirical difficulty index (EDI) is the lowest of the
  4 kinds.
- **lower tail:** where the CDF is close to 0, on an interval that reaches up to 10 times ``r`` above the root.
- **upper tail:** where the CDF is close to 1, on an interval that reaches up to 100 times ``r`` above the root:
  ``F(y) - F(r)`` is flat above the root and curved below it.
- **step:** ``r`` over the range that the CDF's rise covers as the shape varies, with shapes that concentrate the
  distribution. The lower bound reaches down to the support's end and the upper bound up to ``10^8`` times ``r`` above
  the root, so that the CDF looks like a step over the interval: flat on both sides, with a rise much narrower than the
  interval.

  An interpolating solver lands on a plateau, and each evaluation shrinks the interval about as much as 1 step of
  bisection, until the interval shrinks to the rise. The EDI therefore grows with the logarithm of the ratio of the
  interval's width to the rise's width.

The CDFs with whole-line support have a near-linear recipe, with the root next to the CDF's inflection point at the
origin, where the CDF is nearly straight. The support's end 0 is no inflection point of a CDF with half-line support, so
these CDFs have no such recipe.

Each formula gives, per kind, the range of ``r`` that its shapes need. For most distributions, the position of the rise
moves with the shape, so a range of ``r`` that covers the rise for every shape of a recipe also reaches into a tail for
some of the shapes.

In the body and step recipes, the root therefore lies near the start or the end of the rise for many of the tuples.
"""

from dataclasses import dataclass
from enum import Enum

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid


# ==================================================================================================
#  HalfLineRecipeKind
# ==================================================================================================
class HalfLineRecipeKind(Enum):
    """A `HalfLineRecipeKind` is 1 of the 4 kinds of the module docstring, with its distances and its summary.

    Each value holds the arguments of `__init__`, in order. The exponents of ``d1`` are at most 0, because at ``d1 = 1``
    the lower bound lies on the support's end.

    A `ParamSubsetGrid` uses every value of every axis, so no axis may hold more values than its recipe has tuples: the
    body recipe, with few tuples, takes coarse steps of ``r`` and of the distances, and the step recipe's ``d2``, over 8
    decades, takes a coarser step than the tails' distances.
    """

    BODY = (
        (-2.0, -0.5),
        (-2.0, -0.5),
        0.25,
        0.2,
        "Body: $\\param{r}$ over the range that the CDF's rise covers as the shape varies, with the root in the rise "
        "or near its start or end, on an interval narrower than $\\param{r}$",
    )
    LOWER_TAIL = (
        (-2.0, 0.0),
        (-2.0, 1.0),
        0.05,
        0.1,
        "Lower tail: the root where the CDF is close to 0, on an interval that reaches up to 10 times $\\param{r}$ "
        "above the root",
    )
    UPPER_TAIL = (
        (-2.0, 0.0),
        (-2.0, 2.0),
        0.05,
        0.1,
        "Upper tail: the root where the CDF is close to 1, on an interval that reaches up to 100 times $\\param{r}$ "
        "above the root",
    )
    STEP = (
        (-1.0, 0.0),
        (0.1, 8.0),
        0.1,
        0.01,
        "Step: shapes that concentrate the distribution, with $\\param{r}$ over the range that the CDF's rise covers "
        "as the shape varies and the root in the rise or near its start or end; the lower bound up to the support's "
        "end and the upper bound up to $10^{8}$ times $\\param{r}$ above the root, over which the CDF looks like a "
        "step",
    )

    def __init__(
        self,
        log10_range_of_d1: tuple[float, float],
        log10_range_of_d2: tuple[float, float],
        log10_step_of_distances: float,
        default_log10_step_of_r: float,
        summary_start: str,
    ) -> None:
        """Store the kind's distances and their step, its default step of ``r`` and the start of its summary."""
        self.log10_range_of_d1 = log10_range_of_d1
        self.log10_range_of_d2 = log10_range_of_d2
        self.log10_step_of_distances = log10_step_of_distances
        self.default_log10_step_of_r = default_log10_step_of_r
        self.summary_start = summary_start

    def recipe(self, spec: "HalfLineRecipeSpec") -> ParamSubsetGrid:
        """Return the recipe of this kind: a subset of the grid of the shapes, ``r``, ``d1`` and ``d2``."""
        if spec.log10_step_of_r is None:
            log10_step_of_r = self.default_log10_step_of_r
        else:
            log10_step_of_r = spec.log10_step_of_r
        shape_text = "".join(rf"$\param{{{axis.param_name}}}$, " for axis in spec.shape_axes)
        return ParamSubsetGrid(
            axes=(
                *spec.shape_axes,
                ParamAxis("r", *spec.log10_range_of_r, log10_step_of_r, ParamNotation.POW10),
                ParamAxis("d1", *self.log10_range_of_d1, self.log10_step_of_distances, ParamNotation.POW10),
                ParamAxis("d2", *self.log10_range_of_d2, self.log10_step_of_distances, ParamNotation.POW10),
            ),
            n_tuples=spec.n_tuples,
            summary=rf"{self.summary_start}: {shape_text}$\param{{r}}$, $\param{{d1}}$ and $\param{{d2}}$.",
        )


# ==================================================================================================
#  HalfLineRecipeSpec
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class HalfLineRecipeSpec:
    """`HalfLineRecipeSpec` holds a formula's settings for 1 recipe of a CDF with half-line support.

    Attributes:
        shape_axes: The axes of the formula's shape parameters.
        log10_range_of_r: The range of the exponents of ``r``.
        n_tuples: The number of tuples that the recipe spreads over the product of its axes, before invalid tuples
            are dropped.
        log10_step_of_r: The step of the exponents of ``r``, or None for the kind's default. A step recipe whose
            shapes concentrate the distribution needs a finer step, so that the CDF's rise holds several values of
            ``r``; a recipe whose range of ``r`` is not a whole number of the default steps takes a step that divides
            it, because a `ParamAxis` must span a whole number of steps.
    """

    shape_axes: tuple[ParamAxis, ...]
    log10_range_of_r: tuple[float, float]
    n_tuples: int
    log10_step_of_r: float | None = None


# ==================================================================================================
#  half_line_recipes
# ==================================================================================================
def half_line_recipes(
    *,
    body: HalfLineRecipeSpec,
    lower_tail: HalfLineRecipeSpec,
    upper_tail: HalfLineRecipeSpec,
    step: HalfLineRecipeSpec,
) -> tuple[ParamRecipe, ...]:
    """Return the 4 recipes of a CDF with half-line support, 1 per kind of the module docstring, in that order."""
    specs = (
        (HalfLineRecipeKind.BODY, body),
        (HalfLineRecipeKind.LOWER_TAIL, lower_tail),
        (HalfLineRecipeKind.UPPER_TAIL, upper_tail),
        (HalfLineRecipeKind.STEP, step),
    )
    return tuple(kind.recipe(spec) for kind, spec in specs)
