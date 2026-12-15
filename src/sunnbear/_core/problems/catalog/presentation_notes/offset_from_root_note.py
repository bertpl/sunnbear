"""This module holds the presentation note that explains how `offset_from_root` computes the offset of x from a root."""


def offset_from_root_note(root_latex: str, *, shift_text: str = r"$\c$") -> str:
    r"""Return the note on how `offset_from_root` computes ``u``, the offset of x from the root.

    The note names the offset ``\tmp{u}``, which the formula's presentation must define in its `definitions`.

    Args:
        root_latex: The symbol of the root at ``c = 0``, as LaTeX without dollar signs.
        shift_text: The formula's shift of x as a text for a reader, with its math between dollar signs.
    """
    return (
        rf"$\tmp{{u}}$ is computed from the exact sum of ${root_latex}$ and {shift_text}, split into its rounded value "
        r"and its rounding error, so that at most 1 float of $\x$ around the root gives $\tmp{u} = 0$."
    )
