"""`FormulaLatex` holds a formula's math as rendered LaTeX, with its parameters' symbols or with their values."""

from dataclasses import dataclass


# ==================================================================================================
#  FormulaLatex
# ==================================================================================================
@dataclass(frozen=True)
class FormulaLatex:
    r"""`FormulaLatex` holds a formula's math as LaTeX, with each placeholder replaced by a symbol or a value.

    `FormulaPresentation.latex_with_symbols` gives it with each parameter's symbol, and
    `FormulaPresentation.latex_with_values` with the values of 1 parameter tuple. The LaTeX keeps the markers of
    sunnbear's LaTeX notation, which the package's docstring describes.

    Attributes:
        definitions: The temporary variables and intermediate functions that the expression uses, in order, each as
            a pair of its left side and its right side.
        expression: The right side of ``f(\x, \c) = …``.
        interval: The interval that `Formula.interval_bounds` returns, in LaTeX, such as ``[-2, 2]``.
    """

    definitions: tuple[tuple[str, str], ...]
    expression: str
    interval: str

    @property
    def display(self) -> str:
        r"""Return the definitions and ``f(\x, \c) = `` plus the expression as 1 LaTeX display.

        With definitions, the display is an ``aligned`` environment of 1 line per definition, then the line of
        ``f(\x, \c)``, aligned at their ``=``; without, it is the 1 line ``f(\x, \c) = …``.
        """
        lines = (*self.definitions, (r"f(\x, \c)", self.expression))
        if len(lines) > 1:
            body = r" \\ ".join(f"{left} &= {right}" for left, right in lines)
            return rf"\begin{{aligned}} {body} \end{{aligned}}"
        else:
            left, right = lines[0]
            return f"{left} = {right}"
