"""This module holds the shared presentation notes of the formulas that shift or stretch x."""


def shifts_or_stretches_x_note(*, domain_name: str = "domain") -> str:
    """Return the note on how ``c`` moves the function; `root_moves_by_c_note` gives the root's location.

    Args:
        domain_name: The word for the function's domain, such as "support" for a density.
    """
    return (
        rf"Where a shift by $\c$ would move an end of the {domain_name} toward the nearer bound of the interval, $\x$ "
        r"is stretched about that end instead, so no end comes closer to its bound than at $\c = 0$."
    )


def shifted_or_stretched_offset_from_root_note(root_latex: str = r"\param{r}") -> str:
    r"""Return the note on how a formula that shifts or stretches x computes the offset from the root, ``\Delta``.

    The note names ``\tmp{u}``, which the formula's presentation must define in its `definitions`.

    Args:
        root_latex: The root at ``c = 0``, as LaTeX without dollar signs. If the root is a sum, the caller includes
            the parentheses around it.
    """
    return (
        rf"$\Delta = \tmp{{u}} - {root_latex}$ is the offset from the root. It equals $\x - \c - {root_latex}$ times "
        rf"the factor by which $\x$ is stretched; that factor is 1 where $\c$ shifts $\x$. $\x - \c - {root_latex}$ is "
        rf"computed from the exact sum of ${root_latex}$ and $\c$, so that at most 1 float of $\x$ around the root "
        r"gives $\Delta = 0$."
    )


def shifted_or_stretched_position_and_offsets_note(
    *, domain_name: str = "domain", root_latex: str = r"\param{r}"
) -> str:
    r"""Return the note on how `shifted_or_stretched_position_and_offsets` computes ``u`` and the offset from the root.

    The note names ``\tmp{u}``, which the formula's presentation must define in its `definitions`, and calls the
    offset ``\Delta``.

    Args:
        domain_name: The word for the function's domain, such as "support" for a density.
        root_latex: The root at ``c = 0``, as LaTeX without dollar signs. If the root is a sum, the caller includes
            the parentheses around it.
    """
    return (
        rf"{shifted_or_stretched_offset_from_root_note(root_latex)} $\tmp{{u}}$ is computed from the distance of $\x$ "
        rf"to an end of the {domain_name}, so that $\tmp{{u}}$ keeps full precision next to that end."
    )
