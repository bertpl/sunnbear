"""This module holds the note of every formula that computes the offset of x from its root with `offset_from_root`."""


def offset_from_root_note(root_latex: str, *, shift_latex: str = r"\c") -> str:
    """Return the note on how `offset_from_root` computes ``u``.

    Args:
        root_latex: The symbol of the root at ``c = 0``.
        shift_latex: The amount by which the formula shifts x: ``c``, or a multiple of it.
    """
    return (
        rf"$\tmp{{u}}$ is computed from the exact sum of ${root_latex}$ and ${shift_latex}$, split into its rounded "
        r"value and its rounding error, so that it is not 0 on several floats of $\x$ around the root."
    )
