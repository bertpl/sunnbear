"""This module holds what the activation function formulas share: their 3 recipes.

Every formula of the category is ``A(x - c - x0) - A(-x0)`` on ``[a, b]``, with ``x0`` the location of the
activation's origin relative to the root. The 3 recipes differ in where the root lies relative to the origin, and each
is a spread subset of its parameters, with every axis running over powers of 10 whose exponents lie `LOG10_STEP` apart:

- right of the origin, ``x0`` from -10^2 to -10^-1;
- left of the origin, ``x0`` from 10^-1 to ``10^highest_log10_x0_left_of_origin``;
- at the origin, ``x0 = 0``, the plain activation function.

``x0`` spans the same magnitudes as the bounds, because what matters is where the origin lies relative to the interval:
far beyond a bound, the function on the interval is the line or the tail of the activation alone.
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# Every axis of the recipes runs over powers of 10 whose exponents lie this far apart.
LOG10_STEP = 0.05

# The recipe at the origin holds ``x0`` at 0, so its grid has 1 axis fewer than the 2 recipes off the origin and
# takes fewer tuples.
N_TUPLES_OFF_ORIGIN = 250
N_TUPLES_AT_ORIGIN = 100


def activation_recipes(
    *,
    highest_log10_x0_left_of_origin: float = 2.0,
    alpha_axis: ParamAxis | None = None,
    n_tuples_right_of_origin: int = N_TUPLES_OFF_ORIGIN,
    n_tuples_left_of_origin: int = N_TUPLES_OFF_ORIGIN,
    n_tuples_at_origin: int = N_TUPLES_AT_ORIGIN,
) -> tuple[ParamRecipe, ...]:
    """Return the 3 recipes of an activation function formula, with ``a`` and ``b`` from 10^-1 to 10^2 in magnitude.

    A formula sets its own tuple count for a recipe whose candidates the benchmark suites pick far more or far less
    often than a random draw within each difficulty bin would.

    Args:
        highest_log10_x0_left_of_origin: The exponent of the largest ``x0`` of the recipe with the root left of the
            origin; a formula whose level ``A(-x0)`` underflows sooner ends the recipe earlier.
        alpha_axis: The axis of the formula's shape parameter ``alpha``, which every recipe then sweeps too, as its
            first axis; None for a formula without it.
        n_tuples_right_of_origin: The number of tuples of the recipe with the root right of the origin.
        n_tuples_left_of_origin: The number of tuples of the recipe with the root left of the origin.
        n_tuples_at_origin: The number of tuples of the recipe with the root at the origin.
    """
    a_axis = ParamAxis("a", -1.0, 2.0, LOG10_STEP, ParamNotation.NEG_POW10)
    b_axis = ParamAxis("b", -1.0, 2.0, LOG10_STEP, ParamNotation.POW10)
    if alpha_axis is not None:
        leading_axes: tuple[ParamAxis, ...] = (alpha_axis,)
        alpha_text = rf"$\param{{alpha}}$ from $10^{{{alpha_axis.start:g}}}$ to $10^{{{alpha_axis.stop:g}}}$, "
    else:
        leading_axes = ()
        alpha_text = ""
    bounds_text = r"$\param{a}$ from $-10^{2}$ to $-10^{-1}$ and $\param{b}$ from $10^{-1}$ to $10^{2}$"
    x0_left_end_text = f"10^{{{highest_log10_x0_left_of_origin:g}}}"
    return (
        ParamSubsetGrid(
            axes=(*leading_axes, ParamAxis("x0", -1.0, 2.0, LOG10_STEP, ParamNotation.NEG_POW10), a_axis, b_axis),
            n_tuples=n_tuples_right_of_origin,
            summary=(
                rf"The root right of the origin: {alpha_text}$\param{{x0}}$ from $-10^{{2}}$ to $-10^{{-1}}$, "
                + bounds_text
                + "."
            ),
        ),
        ParamSubsetGrid(
            axes=(
                *leading_axes,
                ParamAxis("x0", -1.0, highest_log10_x0_left_of_origin, LOG10_STEP, ParamNotation.POW10),
                a_axis,
                b_axis,
            ),
            n_tuples=n_tuples_left_of_origin,
            summary=(
                rf"The root left of the origin: {alpha_text}$\param{{x0}}$ from $10^{{-1}}$ to ${x0_left_end_text}$, "
                + bounds_text
                + "."
            ),
        ),
        ParamSubsetGrid(
            axes=(*leading_axes, ParamAxis("x0", 0.0, 0.0, 1.0), a_axis, b_axis),
            n_tuples=n_tuples_at_origin,
            summary=(
                r"The root at the origin, $\param{x0} = 0$, where the function is the plain activation function: "
                + alpha_text
                + bounds_text
                + "."
            ),
        ),
    )
