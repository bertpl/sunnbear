"""This module holds what the densities with whole-line support share: recipes, a note, and ``|y| - |r|``.

The recipes put the root on a flank and split at the density's origin ``x = 0``, because a logarithmic axis of a bound
cannot cross 0:

- **left flank, before the origin:** ``r < b < 0``;
- **left flank, past the origin:** ``r < 0 < b``;
- **right flank, before the origin:** ``0 < a < r``;
- **right flank, past the origin:** ``a < 0 < r``.

``r`` steps by 10^0.02, finer than the bounds' 10^0.05, because 1 step of 10^0.05 of ``r`` moves the test problems'
diversity features by more than the distance between neighboring test problems of the catalog. ``|r|`` runs from
10^-1 to at most 10^2, and the bound on the root's side of the origin from 10^-0.7 to 10^2.3, so that it can lie
beyond the root at every ``r``; the other bound runs from 10^-2 to 10^2 in magnitude.
"""

import numba

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRecipe, ParamSubsetGrid

# The note of every symmetric density, which takes the root on its left flank only.
SYMMETRIC_DENSITY_NOTE = (
    "A symmetric density takes the root on its left flank only: the right flank gives the mirror images of the same "
    "test problems."
)

# The steps of the recipes' logarithmic axes: ``r`` and the bounds.
LOG10_STEP_OF_R = 0.02
LOG10_STEP_OF_BOUNDS = 0.05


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
        n_tuples_left: The tuples of the 2 recipes with the root on the left flank: before and past the origin.
        n_tuples_right: The same for the right flank, or None for a symmetric density, which takes the left flank only.
        highest_log10_r_on_left_flank: The exponent of the largest ``|r|`` on the left flank; a density whose level
            ``p(r)`` falls below ``2^-1000`` sooner ends there.
        origin_name: What the recipes' summaries call the origin ``x = 0``: "the mode" where the mode lies there.
    """
    shape_text = "".join(rf"$\param{{{axis.param_name}}}$, " for axis in shape_axes)
    r_left = ParamAxis("r", -1.0, highest_log10_r_on_left_flank, LOG10_STEP_OF_R, ParamNotation.NEG_POW10)
    a_left = ParamAxis("a", -0.7, 2.3, LOG10_STEP_OF_BOUNDS, ParamNotation.NEG_POW10)
    recipes: list[ParamRecipe] = [
        ParamSubsetGrid(
            axes=(
                *shape_axes,
                r_left,
                a_left,
                ParamAxis("b", -2.0, 2.0, LOG10_STEP_OF_BOUNDS, ParamNotation.NEG_POW10),
            ),
            n_tuples=n_tuples_left[0],
            summary=(
                rf"The root on the left flank and the interval before {origin_name}, $\param{{r}} < \param{{b}} < 0$: "
                rf"{shape_text}$\param{{r}}$, $\param{{a}}$ and $\param{{b}}$."
            ),
        ),
        ParamSubsetGrid(
            axes=(*shape_axes, r_left, a_left, ParamAxis("b", -2.0, 2.0, LOG10_STEP_OF_BOUNDS, ParamNotation.POW10)),
            n_tuples=n_tuples_left[1],
            summary=(
                rf"The root on the left flank and the interval past {origin_name}, $\param{{r}} < 0 < \param{{b}}$: "
                rf"{shape_text}$\param{{r}}$, $\param{{a}}$ and $\param{{b}}$."
            ),
        ),
    ]
    if n_tuples_right is not None:
        r_right = ParamAxis("r", -1.0, 2.0, LOG10_STEP_OF_R, ParamNotation.POW10)
        b_right = ParamAxis("b", -0.7, 2.3, LOG10_STEP_OF_BOUNDS, ParamNotation.POW10)
        recipes += [
            ParamSubsetGrid(
                axes=(
                    *shape_axes,
                    r_right,
                    ParamAxis("a", -2.0, 2.0, LOG10_STEP_OF_BOUNDS, ParamNotation.POW10),
                    b_right,
                ),
                n_tuples=n_tuples_right[0],
                summary=(
                    rf"The root on the right flank and the interval before {origin_name}, "
                    rf"$0 < \param{{a}} < \param{{r}}$: {shape_text}$\param{{r}}$, $\param{{a}}$ and $\param{{b}}$."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    *shape_axes,
                    r_right,
                    ParamAxis("a", -2.0, 2.0, LOG10_STEP_OF_BOUNDS, ParamNotation.NEG_POW10),
                    b_right,
                ),
                n_tuples=n_tuples_right[1],
                summary=(
                    rf"The root on the right flank and the interval past {origin_name}, "
                    rf"$\param{{a}} < 0 < \param{{r}}$: {shape_text}$\param{{r}}$, $\param{{a}}$ and $\param{{b}}$."
                ),
            ),
        ]
    return tuple(recipes)


@numba.njit
def abs_value_difference(r: float, u: float) -> float:
    """Return ``|r + u| - |r|`` with a single rounding, so with full precision next to ``u = 0``.

    While ``r + u`` lies on the side of 0 that ``r`` lies on, it is ``+-u``; across 0 it is ``+-(2*r + u)``.
    """
    y = r + u
    if r >= 0.0:
        if y >= 0.0:
            return u
        else:
            return -(2.0 * r + u)
    elif y <= 0.0:
        return -u
    else:
        return 2.0 * r + u
