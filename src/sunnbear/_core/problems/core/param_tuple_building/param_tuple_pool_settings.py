"""`ParamTuplePoolSettings` holds the settings that decide how even a `ParamTuplePool` is, and its build time."""

from dataclasses import dataclass
from typing import Self


# ==================================================================================================
#  ParamTuplePoolSettings
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ParamTuplePoolSettings:
    """`ParamTuplePoolSettings` holds the settings that decide how even a `ParamTuplePool` is, and its build time.

    A walk (`GoldenRatioWalk`) visits the combinations of a recipe 1 by 1, to find the valid ones for its pool
    (`ParamTuplePool`).

    Attributes:
        target_pool_size: The number of valid combinations at which the walk stops. A recipe with a larger `n_tuples`
            gets a pool of `n_tuples` combinations.
        max_visited_combinations: The number of visited combinations, valid or not, at which the walk stops even if it
            has found fewer valid ones than the pool needs.
        n_compared_walks: The number of walks to compare. Each has another order of the combinations, and the one whose
            first combinations are spread most evenly is used.
    """

    target_pool_size: int
    max_visited_combinations: int
    n_compared_walks: int

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def for_catalog(cls) -> Self:
        """Return the settings for the catalog's formulas, which a user's own formulas get too."""
        return cls(target_pool_size=10_000, max_visited_combinations=1_000_000, n_compared_walks=8)
