r"""This package declares what a reader sees of each function that several of the catalog's formulas share.

Each module holds 1 `SharedFunctionPresentation`, which gives the function 1 notation in every formula, through its
LaTeX command. Importing this package registers each of them with `SharedFunctionPresentationRegistry`, where
`FormulaPresentation` looks up the commands in a formula's texts.

The declarations follow 2 conventions:

- **the argument of a function is ``\x``** in its symbols, summary and note, as in the definitions that the formulas
  give themselves. A temporary variable such as ``\tmp{u}`` would clash with the formulas' own.
- **the value of the negative side comes before that of the positive side** in a function with 1 value per sign of its
  argument, in its command as in its code.
"""

from sunnbear._core.problems.presentation import SharedFunctionPresentationRegistry

from .split_slope import SPLIT_SLOPE

for _presentation in (SPLIT_SLOPE,):
    SharedFunctionPresentationRegistry.register_presentation(_presentation)
