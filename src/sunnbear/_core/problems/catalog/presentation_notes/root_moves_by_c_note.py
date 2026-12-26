"""This module holds the presentation note that says where a formula's root lies for each value of ``c``."""


def root_moves_by_c_note(root_latex: str) -> str:
    r"""Return the note that the root lies at ``x = r + c``, the same point of the function's curve for every ``c``.

    The note holds only for a formula in which ``c`` transforms x such that the root moves by exactly ``c``, as a shift
    of x by ``c`` and a stretch of x that takes ``r`` to ``r + c`` do. It does not hold where ``c`` multiplies x by a
    factor such as ``exp(c)``, or where ``c`` is added to the function value.

    Args:
        root_latex: The location ``r`` of the root at ``c = 0``, as LaTeX without dollar signs: a symbol such as
            ``\param{r}``, or an expression such as ``1 - \param{d}``.
    """
    return (
        rf"The root lies at $\x = {root_latex} + \c$. For every $\c$, the root is the same point of the curve: the "
        rf"point that lies at $\x = {root_latex}$ when $\c = 0$."
    )
