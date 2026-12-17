"""`FormulaLatex` holds a formula's math as rendered LaTeX, with its parameters' symbols or with their values."""

from dataclasses import dataclass

from .definition_latex import DefinitionLatex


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
        definitions: The definitions that the expression uses, those of shared functions included, in the order in
            which a reader sees them after the expression. `FormulaPresentation.definitions_in_display_order` describes
            that order.
        expression: The right side of ``f(\x, \c) = …``.
        interval: The interval that `Formula.interval_bounds` returns, in LaTeX, such as ``[-2, 2]``.
    """

    definitions: tuple[DefinitionLatex, ...]
    expression: str
    interval: str

    @property
    def display(self) -> str:
        r"""Return ``f(\x, \c) = `` plus the expression, then the definitions, as 1 LaTeX display.

        With definitions, the display is an ``aligned`` environment: first the line of ``f(\x, \c)``, then 1 line per
        definition, all aligned at their ``=``; without, it is the 1 line ``f(\x, \c) = …``.
        """
        if len(self.definitions) > 0:
            lines = (
                rf"f(\x, \c) &= {self.expression}",
                *(f"{definition.left_side} &= {definition.right_side}" for definition in self.definitions),
            )
            return rf"\begin{{aligned}} {r' \\ '.join(lines)} \end{{aligned}}"
        else:
            return rf"f(\x, \c) = {self.expression}"
