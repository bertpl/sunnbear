"""This package holds the open solvers, each a subclass of `Solver` from the solver core.

An open solver does not keep an interval around the root: each iterate depends only on earlier iterates, so iterates
may leave the initial interval, and the solve's result is not guaranteed to lie within ``xtol`` of a root.
`SolveStatus` lists when such a solve is recorded as ``DIVERGED``.

Each solver is a package of its own, holding its solver module, its built-in configs and its presentation. Importing
this package registers the built-in configs and their solvers' presentations; each solver's package imports its
presentation module after its configs module, because defining a presentation checks it against the registered
configs.
"""

from .secant import Secant
