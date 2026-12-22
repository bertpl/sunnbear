"""This module re-exports the classes that give what a reader sees of a solver config.

A caller builds an inspection from a solver config, as in ``SolverConfigInspection(config)``. `SolverConfigInspection`
gives, of a solver config:

- its name, its solver's name, its summary, and its core short name if it is a core config, 1 of the configs whose
  role is used to characterize the test problems;
- its `CoreSolverGroup` if it is a core config: the core configs are grouped by the idea behind their method;
- the publications that it cites, in `cited_publications`, each a `CitedPublication`: a `Publication` with the
  publication's roles;
- the publication that introduces its method, if any.

`SolverConfigInspection.core_configs_by_group` returns all core configs by group, in the order to show them.

A config can be inspected only if its solver has a presentation, which the classes of `sunnbear.inspect.presentation`
declare; every shipped solver has one.
"""

from sunnbear._core.inspection import CitedPublication, SolverConfigInspection
from sunnbear._core.solvers.presentation import CoreSolverGroup

__all__ = ["CitedPublication", "CoreSolverGroup", "SolverConfigInspection"]
