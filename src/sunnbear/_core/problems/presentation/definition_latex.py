"""`DefinitionLatex` holds 1 definition of a formula's math, as LaTeX."""

from dataclasses import dataclass

from .shared_function_presentation import SharedFunctionPresentation


# ==================================================================================================
#  DefinitionLatex
# ==================================================================================================
@dataclass(frozen=True)
class DefinitionLatex:
    r"""`DefinitionLatex` holds 1 definition of a formula's math, as its left side and its right side.

    Attributes:
        left_side: What the definition defines, such as ``\tmp{u}``.
        right_side: Its value, such as ``\x - \c``.
        shared_function_presentation: The presentation of the shared function that the definition defines, or None
            (default) for a temporary variable or an intermediate function of the formula itself.
    """

    left_side: str
    right_side: str
    shared_function_presentation: SharedFunctionPresentation | None = None
