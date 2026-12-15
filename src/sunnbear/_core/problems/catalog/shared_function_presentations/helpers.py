"""This module holds the LaTeX that the functions with 1 value per sign of their argument share."""


def value_per_sign_latex(*, negative: str, positive: str) -> str:
    r"""Return the LaTeX of 2 values in angle brackets: the one for a positive sign above the one for a negative sign.

    The brackets hold a left-aligned ``subarray``. Both signs are equally wide, so the 2 arrows line up. The spaces
    around each arrow keep KaTeX from joining ``-`` and ``\to`` into 1 long arrow in an exponent.

    Args:
        negative: The LaTeX of the value for a negative argument.
        positive: The LaTeX of the value for a positive argument.
    """
    lines = rf"{{+}}\:\to\,{positive} \\[2pt] {{-}}\:\to\,{negative}"
    return rf"\left\langle\begin{{subarray}}{{l}} {lines} \end{{subarray}}\right\rangle"
