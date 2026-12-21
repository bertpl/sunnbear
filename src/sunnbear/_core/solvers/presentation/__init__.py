"""This package holds the classes that declare what a reader sees of a solver and of its configs.

A solver class carries only its algorithm, and a `SolverConfig` only what decides a solve: its solver class, role and
init arguments. What a reader sees of them is declared apart, as a formula's is:

- `SolverPresentation` is the base class of a solver's presentation: a subclass names its solver, as in
  ``class TOMS748Presentation(SolverPresentation, solver=TOMS748)``, and declares the solver's readable name, its
  citations and 1 `SolverConfigPresentation` per config;
- `SolverConfigPresentation` declares a config's readable name, summary, core short name and, where they differ from
  its solver's, its citations;
- `SolverCitation` names 1 publication that a solver cites, by its citation key, with its `PublicationRole`s;
- `SolverPresentationRegistry` finds the presentation of a solver class.

A consumer reads a config's presentation, with its citations resolved to publications, through
`SolverConfigInspection`.
"""

from .citation import PublicationRole, SolverCitation
from .config_presentation import SolverConfigPresentation
from .registry import SolverPresentationRegistry
from .solver_presentation import SolverPresentation

__all__ = [
    "PublicationRole",
    "SolverCitation",
    "SolverConfigPresentation",
    "SolverPresentation",
    "SolverPresentationRegistry",
]
