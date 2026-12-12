"""`ParamPresentation` declares what a reader sees of 1 parameter of a formula: its symbol, and its meaning."""

from dataclasses import KW_ONLY, dataclass


# ==================================================================================================
#  ParamPresentation
# ==================================================================================================
@dataclass(frozen=True)
class ParamPresentation:
    r"""`ParamPresentation` declares what a reader sees of 1 parameter, which a `FormulaPresentation` lists.

    A `ParamPresentation` is the declared form, whose `meaning` still holds the placeholders of parameters; a
    `ParamDescription` is the rendered form, which a consumer reads.

    Attributes:
        name: The parameter's name, as its formula declares it in `Formula.param_names`, such as ``"alpha"``.
        latex_symbol: The parameter's symbol in LaTeX, such as ``r"\alpha"``, which replaces the parameter's
            placeholder when a presentation renders its LaTeX with symbols.
        meaning: What the parameter does, in a sentence for a reader, written only where the formula's expression
            does not make it obvious. The sentence is a text for a reader in sunnbear's LaTeX notation, which the
            package's docstring describes, with its math as ``$…$`` inline and ``$$…$$`` for display. None by default.
    """

    name: str
    _: KW_ONLY
    latex_symbol: str
    meaning: str | None = None
