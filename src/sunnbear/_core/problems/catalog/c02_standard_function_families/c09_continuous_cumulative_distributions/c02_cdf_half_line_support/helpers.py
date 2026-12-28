"""This module holds the recipes of the CDFs with half-line support.

The recipes put the root at ``r > 0``. The bounds lie ``d1*r`` and ``d2*r`` from the root; ``d1`` is at most 1, so the
lower bound lies at or above the support's end 0. The recipes come in 4 kinds, by where the root lies:

- **body:** ``r`` over a range that covers the CDF's rise for every shape, on an interval narrower than ``r``, over
  which the CDF ranges from nearly straight to clearly curved. The empirical difficulty index (EDI) is typically the
  lowest of the 4 kinds.
- **lower tail:** mostly where the CDF is close to 0, on an interval that reaches up to 10 times ``r`` above the root.
- **upper tail:** mostly where the CDF is close to 1, on an interval that reaches up to
  ``10^HIGHEST_LOG10_DISTANCE_ALONG_TAIL`` times ``r`` above the root: there, the CDF is flat above the root and curved
  below it.
- **step:** ``r`` over a range that covers the CDF's rise for every shape, with shapes that concentrate the
  distribution. The lower bound reaches down to the support's end and the upper bound up to
  ``10^HIGHEST_LOG10_DISTANCE_ALONG_TAIL`` times ``r`` above the root. Over a wide interval, the CDF looks like a step:
  flat on both sides, with a rise much narrower than the interval.

  An interpolating solver lands on a plateau, and each evaluation shrinks the interval about as much as 1 step of
  bisection, until the interval shrinks to the rise. The EDI therefore grows with the logarithm of the ratio of the
  interval's width to the rise's width.

The CDFs with whole-line support have a near-linear recipe, with the root next to the CDF's inflection point at the
origin, where the CDF is nearly straight. The support's end 0 is no inflection point of a CDF with half-line support, so
these CDFs have no such recipe.

Each formula gives, per kind, the range of ``r`` that its shapes need. For most distributions, the position of the rise
moves with the shape, so a range of ``r`` that covers the rise for every shape of a recipe also reaches into a tail for
some of the shapes.

Because the range of ``r`` covers the rise for every shape, the root of many body and step tuples lies near the start or
the end of the rise, or in a tail.

The range of ``r`` of a tail recipe is also the same for all of its shapes, so for some shapes the root lies in the rise
or in the other tail.
"""

from dataclasses import dataclass
from enum import Enum

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    HIGHEST_LOG10_DISTANCE_ALONG_TAIL,
    LONGEST_INTERVAL_REMARK,
)
from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# These are shared closing sentences of the recipes' summaries.
HARDER_FURTHER_OUT_REMARK = "Test problems get harder further out in the tail."
HARDER_WHEN_INTERVAL_EXTENDS_BEYOND_ROOT_REMARK = (
    "Test problems get harder as the interval extends further beyond the root."
)
HARDER_WHEN_WIDER_OR_STEEPER_REMARK = "Wider intervals and steeper rises are harder."


# ==================================================================================================
#  HalfLineRecipeKind
# ==================================================================================================
class HalfLineRecipeKind(Enum):
    """A `HalfLineRecipeKind` is 1 of the 4 kinds of the module docstring, with its distances and its summary's text.

    Each value holds the arguments of `__init__`, in order. The exponents of ``d1`` are at most 0, because at ``d1 = 1``
    the lower bound lies on the support's end.

    A `ParamSubsetGrid` needs more tuples than its longest axis has values (`ParamSubsetGrid.n_tuples` gives the limit):

    - the body recipe, with few tuples, takes coarse steps of ``r`` and of the distances;
    - the distances that reach along the right tail span by far the widest range, so they take a coarser step.
    """

    BODY = (
        (-2.0, -0.5),
        0.25,
        (-2.0, -0.5),
        0.25,
        0.2,
        "The root lies in the CDF's rise or in either tail. Over the narrow interval, the CDF ranges from nearly "
        "straight to clearly curved.",
        "",
    )
    LOWER_TAIL = (
        (-2.0, 0.0),
        0.05,
        (-2.0, 1.0),
        0.05,
        0.1,
        "The root mostly lies in the left tail, up to far out, where the CDF is close to 0.",
        (
            r"Near the support's lower end, the CDF grows as a power of $\x$: the higher that power, the harder the "
            "test problems."
        ),
    )
    UPPER_TAIL = (
        (-2.0, 0.0),
        0.05,
        (-2.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL),
        0.2,
        0.1,
        "The root mostly lies in the right tail, up to far out, where the CDF is nearly flat.",
        HARDER_FURTHER_OUT_REMARK,
    )
    STEP = (
        (-1.0, 0.0),
        0.1,
        (0.2, HIGHEST_LOG10_DISTANCE_ALONG_TAIL),
        0.2,
        0.01,
        "The root lies in the CDF's rise or in either tail. The interval ranges from moderately wide to so wide that "
        "the CDF looks like a step.",
        "Wider intervals are harder.",
    )

    def __init__(
        self,
        log10_range_of_d1: tuple[float, float],
        log10_step_of_d1: float,
        log10_range_of_d2: tuple[float, float],
        log10_step_of_d2: float,
        default_log10_step_of_r: float,
        summary_start: str,
        default_remark: str,
    ) -> None:
        """Store the kind's distances and their steps, its default step of ``r`` and its summary's 2 parts.

        The 2nd part, `default_remark`, applies only where a formula's `HalfLineRecipeSpec` gives no remark.
        """
        self.log10_range_of_d1 = log10_range_of_d1
        self.log10_step_of_d1 = log10_step_of_d1
        self.log10_range_of_d2 = log10_range_of_d2
        self.log10_step_of_d2 = log10_step_of_d2
        self.default_log10_step_of_r = default_log10_step_of_r
        self.summary_start = summary_start
        self.default_remark = default_remark

    def recipe(self, spec: "HalfLineRecipeSpec") -> ParamSubsetGrid:
        """Return the recipe of this kind: a subset of the grid of the shapes, ``r``, ``d1`` and ``d2``."""
        if spec.log10_step_of_r is None:
            log10_step_of_r = self.default_log10_step_of_r
        else:
            log10_step_of_r = spec.log10_step_of_r
        remark = self.default_remark if spec.remark is None else spec.remark
        if self.log10_range_of_d2[1] == HIGHEST_LOG10_DISTANCE_ALONG_TAIL:
            remark = f"{remark} {LONGEST_INTERVAL_REMARK}"
        return ParamSubsetGrid(
            axes=(
                *spec.shape_axes,
                ParamAxis("r", *spec.log10_range_of_r, log10_step_of_r, ParamNotation.POW10),
                ParamAxis("d1", *self.log10_range_of_d1, self.log10_step_of_d1, ParamNotation.POW10),
                ParamAxis("d2", *self.log10_range_of_d2, self.log10_step_of_d2, ParamNotation.POW10),
            ),
            n_tuples=spec.n_tuples,
            summary=f"{self.summary_start} {remark}".rstrip(),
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
            that range, because a `ParamAxis` must span a whole number of steps.
        remark: A sentence of the recipe's summary, on its difficulty, or None for the kind's default.
    """

    shape_axes: tuple[ParamAxis, ...]
    log10_range_of_r: tuple[float, float]
    n_tuples: int
    log10_step_of_r: float | None = None
    remark: str | None = None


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
