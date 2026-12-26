"""This module holds the presentation note on where a formula's root lies, and on which point of the curve it is."""


def root_location_note(root_latex: str) -> str:
    r"""Return the note that the root lies at ``x = r + c``, the same point of the original curve for every ``c``.

    The note holds for a formula in which ``c`` shifts or stretches x such that the root moves by exactly ``c``. It does
    not hold where ``c`` scales x by a factor such as ``exp(c)``, or adds to the function value.

    Args:
        root_latex: The location ``r`` of the root at ``c = 0``, as LaTeX without dollar signs: a symbol such as
            ``\param{r}``, or an expression such as ``1 - \param{d}``.
    """
    return (
        rf"The root lies at $\x = {root_latex} + \c$. For every $\c$, it is the same point of the original curve, the "
        rf"one at $\x = {root_latex}$."
    )
