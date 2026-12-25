"""This module holds the presentation notes of the formulas that shift x, or stretch it about an end of the domain."""


def shifts_or_stretches_x_note(*, domain_name: str = "domain", root_latex: str = r"\param{r}") -> str:
    """Return the note on how ``c`` moves the function.

    Args:
        domain_name: The word for the function's domain, such as "support" for a density.
        root_latex: The symbol of the root at ``c = 0``, as LaTeX without dollar signs.
    """
    return (
        rf"Where a shift by $\c$ would move an end of the {domain_name} toward the nearer bound of the interval, $\x$ "
        r"is stretched about that end instead, so no end comes closer to its bound than at $\c = 0$; either way, the "
        rf"root lies at $\x = {root_latex} + \c$."
    )


def shifted_or_stretched_position_and_offsets_note(
    *, domain_name: str = "domain", root_latex: str = r"\param{r}"
) -> str:
    r"""Return the note on how `shifted_or_stretched_position_and_offsets` computes ``y`` and ``u``.

    The note names ``\tmp{y}`` and ``\tmp{u}``, which the formula's presentation must define in its `definitions`.

    Args:
        domain_name: The word for the function's domain, such as "support" for a density.
        root_latex: The symbol of the root at ``c = 0``, as LaTeX without dollar signs.
    """
    return (
        rf"$\tmp{{u}}$ is $\x - \c - {root_latex}$ times the factor by which $\tmp{{y}}$ stretches $\x$; that factor "
        rf"is 1 where $\c$ shifts $\x$. $\x - \c - {root_latex}$ is computed from the exact sum of ${root_latex}$ and "
        r"$\c$, so that at most 1 float of $\x$ around the root gives $\tmp{u} = 0$. $\tmp{y}$ is computed from the "
        rf"distance of $\x$ to the {domain_name}'s end, so that it keeps full precision next to that end."
    )
