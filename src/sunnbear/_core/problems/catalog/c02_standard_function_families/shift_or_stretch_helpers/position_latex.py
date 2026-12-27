"""This module holds the LaTeX of ``u``, the position of ``x`` on the function's own axis.

The LaTeX shows how `shifted_or_stretched_position_and_offsets` computes ``u``.
"""


def position_on_half_line_latex(root_latex: str) -> str:
    """Return the LaTeX of ``u`` for a function that is defined from 0 up to infinity.

    ``x`` is stretched about 0 for ``c > 0``, and shifted for ``c <= 0``.

    Args:
        root_latex: The symbol of the root at ``c = 0``, as LaTeX without dollar signs.
    """
    r = root_latex
    return (
        rf"\begin{{cases}} \frac{{{r}}}{{{r} + \c}} \x & \text{{for}}\: \c > 0 \\ \x - \c & \text{{for}}\: \c \le 0 "
        r"\end{cases}"
    )


# This is the LaTeX of u on a half-line for a formula whose root at c = 0 is its parameter `r`.
HALF_LINE_POSITION_LATEX = position_on_half_line_latex(r"\param{r}")


def position_in_two_ended_domain_latex(upper_end_latex: str, *, root_latex: str = r"\param{r}") -> str:
    """Return the LaTeX of ``u`` for a function that is defined from 0 up to a finite end.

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
