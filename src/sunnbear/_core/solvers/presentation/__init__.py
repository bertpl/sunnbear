"""This package holds the classes that declare what a reader sees of a solver and of its configs.

A solver class carries only its algorithm, and a `SolverConfig` only what decides a solve: its solver class, role and
init arguments. What a reader sees of them is declared in separate classes, as what a reader sees of a
formula is declared in a `FormulaPresentation`:

- the public module `sunnbear.inspect.presentation` describes `SolverPresentation`, `SolverConfigPresentation` and
  `SolverCitation`;
- `CoreSolverGroup` holds the groups of the core solver configs;
- `SolverPresentationRegistry` finds the presentation of a solver class.

A consumer reads a config's presentation, with its citations resolved to publications, through
`SolverConfigInspection`.
"""

from .citation import PublicationRole, SolverCitation
from .config_presentation import SolverConfigPresentation
from .core_solver_group import CoreSolverGroup
from .registry import SolverPresentationRegistry
from .solver_presentation import SolverPresentation

__all__ = [
    "CoreSolverGroup",
    "PublicationRole",
    "SolverCitation",
    "SolverConfigPresentation",
    "SolverPresentation",
    "SolverPresentationRegistry",
]
