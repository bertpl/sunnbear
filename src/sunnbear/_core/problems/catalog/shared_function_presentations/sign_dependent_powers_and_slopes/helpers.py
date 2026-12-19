"""This module holds the LaTeX common to the KaTeX macros of shared functions with 1 parameter per sign of x."""


def value_per_sign_latex(*, negative: str, positive: str) -> str:
    """Return the LaTeX of 2 values in angle brackets: the one for a positive sign above the one for a negative sign."""
    # The brackets hold a left-aligned subarray of 2 lines, each with a sign, an arrow and a value. The characters ``+``
    # and ``-`` are equally wide, so the 2 arrows line up. In an exponent, KaTeX would join ``-`` and ``\to`` into 1
    # long arrow without the spaces around each arrow.
    lines = rf"{{+}}\:\to\,{positive} \\[2pt] {{-}}\:\to\,{negative}"
    return rf"\left\langle\begin{{subarray}}{{l}} {lines} \end{{subarray}}\right\rangle"
