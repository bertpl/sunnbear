"""This module holds the note of every formula that computes the offset of x from its root with `offset_from_root`."""


def offset_from_root_note(root_latex: str) -> str:
    """Return the note on how `offset_from_root` computes ``u``, with `root_latex` the symbol of the root at c = 0."""
    return (
        rf"$\tmp{{u}}$ is computed from the exact sum of ${root_latex}$ and $\c$, split into its rounded value and its "
        r"rounding error, so that it is not 0 on several floats of $\x$ around the root."
    )
