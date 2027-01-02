"""This module holds the 3 shared recipes of the activation function formulas.

Every formula that uses these recipes is ``A(x - c - x0) - A(-x0)`` on ``[a, b]``, with ``x0`` the location of the
activation's origin relative to the root. The 3 recipes differ in where the root lies relative to the origin, and each
is a spread subset of its parameters, with every axis running over powers of 10 whose exponents lie `LOG10_STEP` apart:

- right of the origin, ``x0`` from -10^2 to -10^-1;
- left of the origin, ``x0`` from 10^-1 to ``10^highest_log10_x0_left_of_origin``;
- at the origin, ``x0 = 0``, the plain activation function.

``x0`` spans the same magnitudes as the bounds, because what matters is where the origin lies relative to the interval:
far beyond a bound, the function on the interval is the line or the tail of the activation alone.
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamProductGrid, ParamRecipe

# Every axis of the recipes runs over powers of 10 whose exponents lie this far apart.
LOG10_STEP = 0.05

# The recipe at the origin holds ``x0`` at 0, so its grid has 1 axis fewer than the 2 recipes off the origin and
# takes fewer tuples.
N_TUPLES_OFF_ORIGIN = 250
N_TUPLES_AT_ORIGIN = 100

# These are shared closing sentences of the formulas' recipe summaries.
EASIER_FURTHER_OUT_REMARK = "Test problems get easier further out, where the function around the root is nearly a line."
HARDER_WHEN_WIDER_REMARK = "Test problems get harder as the interval gets wider."
HARDER_WHEN_WIDER_TO_THE_LEFT_REMARK = "Test problems get harder as the interval gets wider, above all to the left."


def activation_recipes(
    *,
    highest_log10_x0_left_of_origin: float = 2.0,
    alpha_axis: ParamAxis | None = None,
    n_tuples_right_of_origin: int = N_TUPLES_OFF_ORIGIN,
    n_tuples_left_of_origin: int = N_TUPLES_OFF_ORIGIN,
    n_tuples_at_origin: int = N_TUPLES_AT_ORIGIN,
    remarks: tuple[str, str, str] | None = None,
) -> tuple[ParamRecipe, ...]:
    """Return the 3 recipes of an activation function formula, with ``a`` and ``b`` from 10^-1 to 10^2 in magnitude.

    A formula can set its own tuple count for a recipe, for example when the benchmark suites pick the recipe's test
    problems far more or far less often than a random draw within each difficulty bin would.

    Args:
        highest_log10_x0_left_of_origin: The exponent of the largest ``x0`` of the recipe with the root left of the
            origin; a formula whose level ``A(-x0)`` underflows sooner ends the recipe earlier.
        alpha_axis: The axis of the formula's shape parameter ``alpha``, which every recipe then sweeps too, as its
            first axis; None for a formula without it.
        n_tuples_right_of_origin: The number of tuples of the recipe with the root right of the origin.
        n_tuples_left_of_origin: The number of tuples of the recipe with the root left of the origin.
        n_tuples_at_origin: The number of tuples of the recipe with the root at the origin.
        remarks: The closing sentences of the 3 recipes' summaries, such as on the difficulty of their test problems, in
            the order of the recipes; None for summaries without one.
    """
    a_axis = ParamAxis("a", -1.0, 2.0, LOG10_STEP, ParamNotation.NEG_POW10)
    b_axis = ParamAxis("b", -1.0, 2.0, LOG10_STEP, ParamNotation.POW10)
    if alpha_axis is not None:
        leading_axes: tuple[ParamAxis, ...] = (alpha_axis,)
    else:
        leading_axes = ()
    summaries = [
        "The root lies right of the activation function's origin, from close to it to far out.",
        "The root lies left of the activation function's origin, from close to it to far out.",
        "The root lies at the activation function's origin, where its 2 sides meet.",
    ]
    if remarks is not None:
        summaries = [f"{summary} {remark}" for summary, remark in zip(summaries, remarks, strict=True)]
    return (
        ParamProductGrid(
            axes=(*leading_axes, ParamAxis("x0", -1.0, 2.0, LOG10_STEP, ParamNotation.NEG_POW10), a_axis, b_axis),
            n_tuples=n_tuples_right_of_origin,
            summary=summaries[0],
        ),
        ParamProductGrid(
            axes=(
                *leading_axes,
                ParamAxis("x0", -1.0, highest_log10_x0_left_of_origin, LOG10_STEP, ParamNotation.POW10),
                a_axis,
                b_axis,
            ),
            n_tuples=n_tuples_left_of_origin,
            summary=summaries[1],
        ),
        ParamProductGrid(
            axes=(*leading_axes, ParamAxis("x0", 0.0, 0.0, 1.0), a_axis, b_axis),
            n_tuples=n_tuples_at_origin,
            summary=summaries[2],
        ),
    )
