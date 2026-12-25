"""This module holds the LaTeX of ``y``, the position of ``x`` on the function's own axis.

The LaTeX shows how `shifted_or_stretched_position_and_offsets` computes ``y``.
"""

# This is the LaTeX of y for a function that is defined from 0 up to infinity: x is stretched about 0 for c > 0, and
# shifted for c <= 0. It writes the root at c = 0 as `\param{r}`, so the formula's root must be its parameter `r`.
HALF_LINE_POSITION_LATEX = (
    r"\begin{cases} \frac{\param{r}}{\param{r} + \c} \x & \text{for}\: \c > 0 \\ \x - \c & \text{for}\: \c \le 0 "
    r"\end{cases}"
)


def position_in_two_ended_domain_latex(upper_end_latex: str, *, root_latex: str = r"\param{r}") -> str:
    """Return the LaTeX of ``y`` for a function that is defined from 0 up to a finite end.

    ``x`` is stretched about 0 for ``c > 0`` and about the upper end for ``c <= 0``.

    Args:
        upper_end_latex: The upper end of the domain, as LaTeX without dollar signs.
        root_latex: The symbol of the root at ``c = 0``, as LaTeX without dollar signs.
    """
    e, r = upper_end_latex, root_latex
    return (
        rf"\begin{{cases}} \frac{{{r}}}{{{r} + \c}} \x & \text{{for}}\: \c > 0 \\ "
        rf"{e} - \frac{{{e} - {r}}}{{{e} - {r} - \c}} ({e} - \x) & \text{{for}}\: \c \le 0 "
        r"\end{cases}"
    )
