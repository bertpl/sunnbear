"""`ParamTuplePool` holds the valid combinations of a recipe from which a subset is picked.

A combination is valid if the formula accepts it. The largest recipes have billions of combinations, which is too many
to check, and too many to pick a subset from. So a pool holds only part of the valid combinations of a large recipe,
spread evenly over all of them.

`ParamTuplePool.from_recipe` finds the valid combinations with a walk (`GoldenRatioWalk`). The walk visits the
combinations of the recipe by their index, in a fixed order. At any point of the walk, the visited combinations are
spread evenly over all combinations of the recipe.

The walk stops when it has found enough valid combinations, or after a maximum number of visited ones.
"""

import hashlib
import itertools
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Self

import numpy as np

from sunnbear._core.problems.core.params import ParamRecipe, ParamTupleValidity
from sunnbear._core.utils.sampling import GoldenRatioWalk

from .param_tuple_pool_settings import ParamTuplePoolSettings

# To measure how even a walk is, the values of each parameter are divided into at most this many groups of neighboring
# values.
#
# With 1 group per value, 2 parameters with many values could have more pairs of values than the number of combinations
# that are counted, so most pairs would have a count of 0 or 1 even for an even walk.
_MAX_GROUPS_PER_PARAM = 12


# ==================================================================================================
#  ParamTuplePool
# ==================================================================================================
@dataclass(frozen=True, kw_only=True, eq=False)
class ParamTuplePool:
    """`ParamTuplePool` holds the valid combinations of a recipe, or an evenly spread part of them for a large recipe.

    The rank of a value is its position among the sorted distinct values of its parameter in the recipe, 0 for the
    lowest one.

    A parameter that has the same value in all combinations of the pool has no column in `ranks`, because it makes no
    difference between them.

    Attributes:
        combination_indices: The index of each combination in the recipe (`ParamRecipe.combination_at`), ascending.
        ranks: The ranks of the combinations' values, 1 row per combination and 1 column per parameter with several
            values.
    """

    combination_indices: np.ndarray
    ranks: np.ndarray

    def __len__(self) -> int:
        """Return the number of combinations."""
        return len(self.combination_indices)

    def compute_positions(self) -> np.ndarray:
        """Return the ranks, scaled so that the lowest rank in the pool is at 0 and the highest at 1, per parameter."""
        lowest_ranks = self.ranks.min(axis=0)
        return (self.ranks - lowest_ranks) / (self.ranks.max(axis=0) - lowest_ranks)

    def compute_share_per_rank(self, i_param: int) -> np.ndarray:
        """Return the share of the pool's combinations at each rank, for the parameter in column `i_param`.

        The shares start at rank 0 and end at the highest rank in the pool. A rank that no combination has gets 0.
        """
        return np.bincount(self.ranks[:, i_param]) / len(self)

    def compute_hash(self) -> str:
        """Return a hash of the combinations' indices, by which to compare 2 pools of the same recipe.

        Pools of different recipes can have the same hash, because the indices don't identify the recipe.
        """
        # the fixed integer size and byte order give the same hash on every platform
        return hashlib.sha256(self.combination_indices.astype("<i8").tobytes()).hexdigest()[:16]

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @classmethod
    def _find_most_even_walk(
        cls, recipe: ParamRecipe, *, n_compared_walks: int, n_compared_indices: int
    ) -> GoldenRatioWalk:
        """Return the walk whose first `n_compared_indices` combinations have the lowest unevenness."""
        n_values_per_param = [len(values) for values in recipe.distinct_values_per_param()]
        walks = GoldenRatioWalk.new_walks(n_items=recipe.n_combinations, n_walks=n_compared_walks)

        def compute_walk_unevenness(walk: GoldenRatioWalk) -> float:
            """Return the unevenness of the walk's first combinations."""
            ranks = cls._compute_ranks(recipe, itertools.islice(walk, n_compared_indices))
            return cls._compute_unevenness(ranks, n_values_per_param=n_values_per_param)

        return min(walks, key=compute_walk_unevenness)

    @staticmethod
    def _compute_ranks(recipe: ParamRecipe, combination_indices: Iterable[int]) -> np.ndarray:
        """Return the ranks of these combinations' values, 1 row per combination and 1 column per parameter."""
        combinations = np.array([recipe.combination_at(index) for index in combination_indices])
        return np.column_stack(
            [
                np.searchsorted(values, column)
                for values, column in zip(recipe.distinct_values_per_param(), combinations.T, strict=True)
            ]
        )

    @staticmethod
    def _compute_unevenness(ranks: np.ndarray, *, n_values_per_param: list[int]) -> float:
        """Return the highest unevenness of the combinations over all pairs of parameters.

        The values of each parameter form at most `_MAX_GROUPS_PER_PARAM` groups of neighboring values. For each pair of
        parameters, the result compares the number of combinations in each pair of groups with the number that an even
        spread gives: it is the chi-square statistic per degree of freedom.

        The result is 0 for a perfectly even spread, and about 1 for random combinations. If fewer than 2
        parameters have several values, the result is 0 too.
        """
        # --- groups of neighboring values -------
        group_columns, share_per_group_per_param = [], []
        for i_param, n_values in enumerate(n_values_per_param):
            if n_values > 1:
                n_groups = min(n_values, _MAX_GROUPS_PER_PARAM)
                group_per_rank = np.arange(n_values) * n_groups // n_values
                group_columns.append(group_per_rank[ranks[:, i_param]])
                share_per_group_per_param.append(np.bincount(group_per_rank) / n_values)

        # --- chi-square per parameter pair ------
        highest_unevenness = 0.0
        for i, j in itertools.combinations(range(len(group_columns)), 2):
            expected_counts = np.outer(share_per_group_per_param[i], share_per_group_per_param[j]) * len(ranks)
            counts = np.zeros_like(expected_counts)
            np.add.at(counts, (group_columns[i], group_columns[j]), 1)
            chi_square = float(((counts - expected_counts) ** 2 / expected_counts).sum())
            highest_unevenness = max(highest_unevenness, chi_square / (counts.size - 1))
        return highest_unevenness

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_recipe(
        cls, recipe: ParamRecipe, *, check_validity: Callable[..., ParamTupleValidity], settings: ParamTuplePoolSettings
    ) -> Self:
        """Walk through the recipe's combinations, and keep the valid ones.

        The walk stops when the pool has `target_pool_size` combinations, or `n_tuples` if that is larger. It also stops
        after `max_visited_combinations` visited ones, and the pool then holds the valid ones among those.

        A recipe with at most `target_pool_size` combinations is visited as a whole. For a larger one, several walks are
        compared first, because in some grids, the first combinations of 1 fixed walk form stripes: parallel lines with
        gaps between them.

        Args:
            recipe: The recipe, which has an `n_tuples`.
            check_validity: The formula's check of a parameter tuple, `Formula.check_param_tuple_validity`.
            settings: The settings that decide when the walk stops, and how many walks are compared.

        Raises:
            ValueError: If the recipe has no `n_tuples`, or if the walk finds fewer valid combinations than its
                `n_tuples`.
        """
        n_tuples, n_combinations = recipe.n_tuples, recipe.n_combinations
        if n_tuples is None:
            raise ValueError("Only a recipe with an n_tuples needs a pool.")

        # --- choose the walk --------------------
        max_pool_size = max(settings.target_pool_size, n_tuples)
        if n_combinations <= max_pool_size:
            walk = GoldenRatioWalk(n_items=n_combinations, step=1)
        else:
            walk = cls._find_most_even_walk(
                recipe, n_compared_walks=settings.n_compared_walks, n_compared_indices=max_pool_size
            )

        # --- keep the valid combinations --------
        n_visited = 0
        valid_indices = []
        for index in itertools.islice(walk, settings.max_visited_combinations):
            n_visited += 1
            if check_validity(*recipe.combination_at(index)):
                valid_indices.append(index)
                if len(valid_indices) == max_pool_size:
                    break
        if len(valid_indices) < n_tuples:
            if n_visited == n_combinations:
                raise ValueError(
                    f"The recipe asks for {n_tuples=:_}, but only {len(valid_indices):_} of its {n_combinations:_} "
                    "combinations are valid."
                )
            else:
                raise ValueError(
                    f"The recipe asks for {n_tuples=:_}, but only {len(valid_indices):_} valid combinations were found "
                    f"among {n_visited:_} of its {n_combinations:_}."
                )

        # --- build the pool ---------------------
        valid_indices.sort()
        ranks = cls._compute_ranks(recipe, valid_indices)
        has_several_values = ranks.max(axis=0) > ranks.min(axis=0)
        return cls(combination_indices=np.array(valid_indices, dtype=np.int64), ranks=ranks[:, has_several_values])
