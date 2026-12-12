"""`ParamDescription` holds what a reader sees of 1 parameter of a formula, with its meaning rendered."""

from dataclasses import dataclass


# ==================================================================================================
#  ParamDescription
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ParamDescription:
    r"""`ParamDescription` holds what a reader sees of 1 parameter, as `FormulaPresentation.param_descriptions` gives.

    A `ParamDescription` is the rendered form, which a consumer reads; a `ParamPresentation` is the declared form, which
    a formula's author writes.

    Attributes:
        name: The parameter's name, such as ``"alpha"``.
        latex_symbol: The parameter's symbol in LaTeX, such as ``r"\alpha"``.
        meaning: What the parameter does, as a text for a reader with each placeholder replaced by its parameter's
            symbol, or None for a parameter whose presentation declares no meaning.
    """

    name: str
    latex_symbol: str
    meaning: str | None
