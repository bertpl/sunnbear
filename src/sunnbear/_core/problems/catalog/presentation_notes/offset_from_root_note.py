"""This module holds the presentation note that explains how `offset_from_root` computes the offset of x from a root."""


def offset_from_root_note(
    root_latex: str, *, shift_latex: str = r"\c", shift_text: str | None = None, root_name: str = "the root"
) -> str:
    r"""Return the note on how `offset_from_root` computes ``\Delta``, the offset of x from the root.

    Args: root_latex: The root at ``c = 0``, as LaTeX without dollar signs. shift_latex: The formula's shift of x, as
        LaTeX without dollar signs. shift_text: The shift as a text for a reader, with its math between dollar signs;
        None to show `shift_latex` alone. root_name: The words for the root from which ``\Delta`` is measured, such as
        "the triple root" if that is not the root of f.
    """
    if shift_text is None:
        shift_text = f"${shift_latex}$"
    return (
        rf"$\Delta = \x - ({root_latex} + {shift_latex})$ is the offset of $\x$ from {root_name}. It is computed from "
        rf"the exact sum of ${root_latex}$ and {shift_text}, split into its rounded value and its rounding error, so "
        rf"that at most 1 float of $\x$ around {root_name} gives $\Delta = 0$."
    )
