"""This module holds what the formulas of a distribution with 2 support ends share: their parameters and interval.

The support runs from 0 to an upper end. The lower bound lies ``d1*r`` below the root, with ``r`` the root's distance to
the lower end; the upper bound lies ``d2*(upper_end - r)`` above the root, with ``upper_end - r`` the root's distance to
the upper end.
"""

from sunnbear._core.problems.presentation import ParamPresentation

# `ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT` presents the parameters `ROOT_AND_DISTANCE_PARAM_NAMES`
# to a reader, for a formula with 2 support ends, whose interval is `interval_in_two_ended_support`.
ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT = (
    ParamPresentation(
        "r",
        latex_symbol="r",
        meaning=r"The location of the root on the distribution's own x-axis, at $\c = 0$, inside the "
        r"support.",
    ),
    ParamPresentation(
        "d1",
        latex_symbol="d_1",
        meaning=r"The distance from the root to the lower bound, as a multiple of $\param{r}$, the root's distance to "
        r"the support's lower end.",
    ),
    ParamPresentation(
        "d2",
        latex_symbol="d_2",
        meaning=r"The distance from the root to the upper bound, as a multiple of the root's distance to the support's "
        r"upper end.",
    ),
)


def interval_in_two_ended_support(r: float, d1: float, d2: float, upper_end: float) -> tuple[float, float]:
    """Return the interval ``[r - d1*r, r + d2*(upper_end - r)]``.

    A distance of 1 puts the bound exactly on its end of the support: ``d1 = 1`` gives ``r - r``, exactly 0, and
    ``d2 = 1`` returns `upper_end` itself, which ``r + (upper_end - r)`` would miss by a rounding.
    """
    if d2 == 1.0:
        return (r - d1 * r, upper_end)
    else:
        return (r - d1 * r, r + d2 * (upper_end - r))


def interval_in_two_ended_support_latex(upper_end_latex: str) -> str:
    """Return the LaTeX of the interval of `interval_in_two_ended_support`, for the upper end in `upper_end_latex`."""
    return rf"[\param{{r}} - \param{{d1}} \param{{r}}, \param{{r}} + \param{{d2}} ({upper_end_latex} - \param{{r}})]"


def position_in_two_ended_support_latex(upper_end_latex: str) -> str:
    """Return the LaTeX of ``y``, the position of ``x`` on the density's own axis, for a support from 0 to an end.

    `upper_end_latex` is the upper end's LaTeX. ``x`` is stretched about 0 for ``c > 0`` and about the upper end for
    ``c <= 0``, as `shifted_or_stretched_position_and_offsets` computes it.
    """
    e = upper_end_latex
    return (
        r"\begin{cases} \frac{\param{r}}{\param{r} + \c} \x & \text{for}\: \c > 0 \\ "
        rf"{e} - \frac{{{e} - \param{{r}}}}{{{e} - \param{{r}} - \c}} ({e} - \x) & \text{{for}}\: \c \le 0 "
        r"\end{cases}"
    )
