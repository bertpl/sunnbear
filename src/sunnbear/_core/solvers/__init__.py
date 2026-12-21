"""This package holds the solver framework: the base classes in `core`, the shipped solvers in families beside `core`.

The package `presentation` declares what a reader sees of a solver and of its configs. Each family, such as
`bracketing`, imports from `core` and `presentation` only.

``SOLVER_IMPLEMENTATIONS.md`` beside this file states what the shipped solvers are for, and their shared
implementation choices.
"""
