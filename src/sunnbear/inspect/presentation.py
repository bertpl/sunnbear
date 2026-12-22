r"""This module re-exports the classes that declare what a reader sees of a formula or a solver.

A formula needs no presentation to build test problems and to be benchmarked, and a solver needs none to be
benchmarked. Only a consumer that shows formulas or solvers to a reader, such as a website, needs their presentations.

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

A solver's presentation declares its names and the publications that it cites:

- `SolverPresentation` is the base class of a solver's presentation: a subclass names its solver, as in
  ``class TOMS748Presentation(SolverPresentation, solver=TOMS748)``, and declares the solver's readable name, its
  citations and 1 `SolverConfigPresentation` per config;
- `SolverConfigPresentation` declares a config's readable name and summary, and the config's own citations where they
  replace its solver's. A core config is a config whose role is used to characterize the test problems; the
  `SolverConfigPresentation` of a core config also declares its core short name and its `CoreSolverGroup`;
- `CoreSolverGroup` groups the core configs by the idea behind their method;
- `SolverCitation` names 1 publication that a solver cites, by its citation key, with the publication's
  `PublicationRole`s.

A consumer reads a formula's presentation through `FormulaInspection`. The module `sunnbear.inspect.problems` exports
that class, and also re-exports the types of a presentation's rendered results, such as `FormulaLatex`. A consumer reads
a solver config's presentation through `SolverConfigInspection`, from the module `sunnbear.inspect.solvers`.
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
from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

__all__ = [
    "PLAIN_MARKER_MACROS",
    "CoreSolverGroup",
    "EffectOfC",
    "FormulaPresentation",
    "LatexTemplate",
    "OtherEffectOfC",
    "ParamPresentation",
    "PublicationRole",
    "ScalesX",
    "ShiftsOrStretchesX",
    "ShiftsSinePhase",
    "ShiftsXOrY",
    "SolverCitation",
    "SolverConfigPresentation",
    "SolverPresentation",
]
