"""This module holds the presentation note that says how ``c`` moves the roots of a formula with several roots."""


def every_root_moves_by_c_note() -> str:
    """Return the note that ``c`` moves every root by ``c``, and that each root stays the same point of the curve.

    The note holds only for a formula in which ``c`` shifts x by ``c``. A formula with 1 root whose location is known
    uses `root_moves_by_c_note`, which gives that location.
    """
    return (
        r"$\c$ shifts the curve along the x-axis, so every root moves by $\c$. Each root stays the same point of the "
        r"curve "
        r"for every $\c$."
    )
