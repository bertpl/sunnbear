r"""This module re-exports the classes that declare what a reader sees of a formula.

A formula needs no presentation to build test problems and to be benchmarked. Only a consumer that shows formulas to
a reader, such as a website, needs a formula's presentation.

- `FormulaPresentation` is the base class of a formula's presentation: a subclass names its formula, as in
  ``class OddPowerPresentation(FormulaPresentation, formula=OddPower)``, and declares the formula's math in LaTeX, its
  summary, its notes and the conditions on its parameters;
- `ParamPresentation` declares a parameter's symbol and meaning;
- `EffectOfC` is the base class of the ways in which a formula applies `c`; a presentation declares an instance of 1 of
  its subclasses, `ShiftsXOrY`, `ScalesX`, `ShiftsOrStretchesX`, `ShiftsSinePhase` or `OtherEffectOfC`;
- `ShiftsXOrY` takes the amount of each shift as a number or as a function of the formula's parameters;
- `LatexTemplate` holds 1 text in sunnbear's LaTeX notation, and `PLAIN_MARKER_MACROS` holds the KaTeX macros that
  render that notation's own commands, such as `\tmp{...}`, as plain LaTeX.

The notation is described in the docstring of the implementation package, `sunnbear._core.problems.presentation`.

A consumer reads a formula's presentation through `FormulaInspection`. The module `sunnbear.inspect.problems` exports
that class, and also re-exports the types of a presentation's rendered results, such as `FormulaLatex`.
"""

from sunnbear._core.problems.presentation import (
    PLAIN_MARKER_MACROS,
    EffectOfC,
    FormulaPresentation,
    LatexTemplate,
    OtherEffectOfC,
    ParamPresentation,
    ScalesX,
    ShiftsOrStretchesX,
    ShiftsSinePhase,
    ShiftsXOrY,
)

__all__ = [
    "PLAIN_MARKER_MACROS",
    "EffectOfC",
    "FormulaPresentation",
    "LatexTemplate",
    "OtherEffectOfC",
    "ParamPresentation",
    "ScalesX",
    "ShiftsOrStretchesX",
    "ShiftsSinePhase",
    "ShiftsXOrY",
]
