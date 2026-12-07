"""This module defines the exception raised when a (u, v) tuple set cannot be constructed."""

from sunnbear._core.exceptions import SunnbearError


class MCTuplesConstructionError(SunnbearError):
    """`MCTuplesConstructionError` is raised when `generate_mc_tuples` cannot build a size that meets its constraints.

    `MCTuplesSolve.run` raises it when a solve's selection fails the check that `MCTuplesSolve.run` documents.
    """
