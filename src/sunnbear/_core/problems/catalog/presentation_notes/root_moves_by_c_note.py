"""This module holds the presentation note that says where a formula's root lies for each value of ``c``."""


def root_moves_by_c_note(root_latex: str, *, shift_latex: str = r"\c") -> str:
    r"""Return the note that ``c`` moves a formula's root from ``x = r`` to ``x = r + shift``, ``shift = c`` by default.

    The note also says that the root stays the same point of the function's curve: only its x-value changes with ``c``.

    The note holds only for a formula in which ``c`` transforms x such that the root moves by exactly ``shift``:

    - It holds if ``c`` shifts x by ``shift``, or stretches x such that the root moves from ``r`` to ``r + shift``.
    - It does not hold if ``c`` stretches x by a factor that moves the root by another distance, such as ``exp(c)``.
    - It does not hold if ``c`` is added to the function value, because the root is then another point of the curve.

    Args:
        root_latex: The location ``r`` of the root at ``c = 0``, as LaTeX without dollar signs: a symbol such as
            ``\param{r}``, or an expression such as ``1 - \param{d}``.
        shift_latex: The distance ``shift`` by which ``c`` moves the root, as LaTeX without dollar signs; it is 0 at
            ``c = 0``.
    """
    return (
        rf"The root lies at $\x = {root_latex} + {shift_latex}$. For every $\c$, the root is the same point of the "
        rf"curve: "
        rf"the point that lies at $\x = {root_latex}$ when $\c = 0$."
    )
