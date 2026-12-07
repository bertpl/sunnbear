"""This module defines the exception raised when a (u, v) tuple set cannot be constructed."""

from sunnbear._core.exceptions import SunnbearError


class MCTuplesConstructionError(SunnbearError):
    """`MCTuplesConstructionError` is raised when `generate_mc_tuples` cannot build a size that meets its constraints.

    `MCTuplesSolve.run` raises it after a solve when:

    - max-div's selection misses the dummy rotational sibling tuple or a base tuple of the size below;
    - an LHS lane or a tile of the size does not hold exactly 1 tuple.
    """
