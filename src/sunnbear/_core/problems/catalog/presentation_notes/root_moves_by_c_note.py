"""This module holds the presentation note that says where a formula's root lies for each value of ``c``."""


def root_moves_by_c_note(root_latex: str) -> str:
    r"""Return the note that ``c`` moves a formula's root from ``x = r`` to ``x = r + c``.

    The note also says that the root stays the same point of the function's curve: only its x-value changes with ``c``.

    The note holds only for a formula in which ``c`` transforms x such that the root moves by exactly ``c``:

    - It holds if ``c`` shifts x by ``c``, or stretches x such that the root moves from ``r`` to ``r + c``.
    - It does not hold if ``c`` stretches x by another factor, such as ``exp(c)``, because the root then moves by
      another distance.
    - It does not hold if ``c`` is added to the function value, because the root is then another point of the curve.

    Args:
        root_latex: The location ``r`` of the root at ``c = 0``, as LaTeX without dollar signs: a symbol such as
            ``\param{r}``, or an expression such as ``1 - \param{d}``.
    """
    return (
        rf"The root lies at $\x = {root_latex} + \c$. For every $\c$, the root is the same point of the curve: the "
        rf"point that lies at $\x = {root_latex}$ when $\c = 0$."
    )
