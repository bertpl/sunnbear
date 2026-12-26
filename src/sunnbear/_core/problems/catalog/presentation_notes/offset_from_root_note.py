"""This module holds the presentation note that explains how `offset_from_root` computes the offset of x from a root."""


def offset_from_root_note(root_latex: str, *, shift_latex: str = r"\c", shift_text: str | None = None) -> str:
    r"""Return the note on how `offset_from_root` computes ``\Delta``, the offset of x from the root.

    Args:
        root_latex: The symbol of the root at ``c = 0``, as LaTeX without dollar signs.
        shift_latex: The formula's shift of x, as LaTeX without dollar signs.
        shift_text: The shift as a text for a reader, with its math between dollar signs; None for the math alone.
    """
    if shift_text is None:
        shift_text = f"${shift_latex}$"
    return (
        rf"$\Delta = \x - {shift_latex} - {root_latex}$ is the offset of $\x$ from the root. It is computed from the "
        rf"exact sum of ${root_latex}$ and {shift_text}, split into its rounded value and its rounding error, so that "
        rf"at "
        r"most 1 float of $\x$ around the root gives $\Delta = 0$."
    )
