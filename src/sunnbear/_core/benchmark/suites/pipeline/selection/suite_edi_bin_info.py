"""`SuiteEdiBinInfo` holds the EDI bins of 1 benchmark suite: which bins share a quota, and how full each bin is.

A suite of size N has N bins, whose EDI bounds `EdiBinMapping.bin_edges` gives, and holds 1 test problem per bin where
its pool allows. The pool is the candidates among which the suite is selected.

A bin has a quota of 1 test problem, and the pool may hold no candidate for it. Such a bin merges with neighboring
bins into a merged bin, which has the sum of their quotas:

- **the pairs are fixed by position:** counted from the first bin of its difficulty tier, bins 1 and 2 form a pair,
  bins 3 and 4 the next, and so on; 2 neighboring pairs form a group of 4 bins, and so on, up to the whole tier;
- **only a bin that cannot fill its quota merges:** a group of 2, 4, 8, ... bins splits into its 2 halves only when
  each half holds at least as many candidates as its quota, so every other bin of the tier keeps its own quota;
- **no merge crosses into another tier:** the largest merged bin is a whole tier.

With the candidate counts `0 0 1 5 1 1 1 1` in the 8 bins of a tier, the first 4 bins form 1 merged bin with a quota
of 4, and the other 4 bins each keep a quota of 1.

The rule gives 1 result for every pool, so it needs no tie-break. Each suite's merges follow from its own pool, tier
by tier, and no suite inherits the merges of another.
"""

from dataclasses import dataclass, replace
from typing import Any, Self

import numpy as np

from .difficulty_tier import DifficultyTier
from .edi_bin_mapping import EdiBinMapping


# ==================================================================================================
#  SuiteEdiBinInfo
# ==================================================================================================
@dataclass(frozen=True)
class SuiteEdiBinInfo:
    """A `SuiteEdiBinInfo` holds the merged bins of 1 suite, and the candidates and test problems per bin.

    The number of bins without a test problem measures how far the catalog is from filling every bin of the suite. A
    suite leaves a bin without a test problem only when its pool holds no candidate there, so for a suite that is
    selected from all candidates, that number is a property of the catalog alone.

    Attributes:
        suite_size: The suite's size, which is its number of bins.
        merged_bin_ranges: Each merged bin, as the range `(start, stop)` of the indices of its bins, `stop` excluded,
            in increasing order. A bin outside every range keeps its own quota of 1.
        n_candidates_per_bin: The number of candidates of the suite's pool in each bin.
        n_test_problems_per_bin: The number of the suite's test problems in each bin; ``None`` for bins that were
            derived from a pool without a selection.
    """

    suite_size: int
    merged_bin_ranges: tuple[tuple[int, int], ...]
    n_candidates_per_bin: tuple[int, ...]
    n_test_problems_per_bin: tuple[int, ...] | None = None

    # --------------------------------------------------------------------------
    #  Main API
    # --------------------------------------------------------------------------
    def list_quota_bin_ranges(self) -> list[tuple[int, int]]:
        """Return the ranges of bins that each have 1 quota, in increasing order: merged bins and single bins.

        Each range `(start, stop)`, `stop` excluded, has a quota of `stop - start` test problems. Together the ranges
        hold every bin once.
        """
        merged_bin_indices = {idx for start, stop in self.merged_bin_ranges for idx in range(start, stop)}
        single_bin_ranges = [(idx, idx + 1) for idx in range(self.suite_size) if idx not in merged_bin_indices]
        return sorted([*self.merged_bin_ranges, *single_bin_ranges])

    def count_bins_without_candidate(self) -> dict[DifficultyTier, int]:
        """Return, per difficulty tier, the number of bins in which the suite's pool holds no candidate."""
        return self._count_empty_bins_per_tier(self.n_candidates_per_bin)

    def count_bins_without_test_problem(self) -> dict[DifficultyTier, int]:
        """Return, per difficulty tier, the number of bins in which the suite holds no test problem.

        Raises:
            ValueError: If the bins were derived from a pool without a selection.
        """
        if self.n_test_problems_per_bin is None:
            raise ValueError("These bins hold no test problem counts, because no suite was selected with them.")
        else:
            return self._count_empty_bins_per_tier(self.n_test_problems_per_bin)

    def with_test_problem_edis(self, edi_bin_mapping: EdiBinMapping, test_problem_edis: np.ndarray) -> Self:
        """Return these bins with the number of test problems per bin of a suite whose EDIs are `test_problem_edis`.

        `edi_bin_mapping` must be the mapping that the bins were derived from.
        """
        bin_indices = edi_bin_mapping.bin_indices(test_problem_edis, suite_size=self.suite_size)
        return replace(
            self, n_test_problems_per_bin=tuple(np.bincount(bin_indices, minlength=self.suite_size).tolist())
        )

    def to_json_values(self) -> dict[str, Any]:
        """Return the bins as JSON values, 1 key per attribute."""
        return {
            "suite_size": self.suite_size,
            "merged_bin_ranges": [list(bin_range) for bin_range in self.merged_bin_ranges],
            "n_candidates_per_bin": list(self.n_candidates_per_bin),
            "n_test_problems_per_bin": (
                list(self.n_test_problems_per_bin) if self.n_test_problems_per_bin is not None else None
            ),
        }

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _count_empty_bins_per_tier(self, n_items_per_bin: tuple[int, ...]) -> dict[DifficultyTier, int]:
        """Return, per difficulty tier, the number of the tier's bins whose count in `n_items_per_bin` is 0."""
        n_tier_bins = EdiBinMapping.n_bins_per_tier(self.suite_size)
        return {
            tier: sum(
                1 for count in n_items_per_bin[tier_index * n_tier_bins : (tier_index + 1) * n_tier_bins] if not count
            )
            for tier_index, tier in enumerate(DifficultyTier)
        }

    @staticmethod
    def _merge_tier_bins(n_candidates_per_bin: np.ndarray) -> list[tuple[int, int]]:
        """Return the merged bins of 1 difficulty tier, as ranges `(start, stop)` of the tier's own bin indices.

        The module docstring gives the rule. The tier's number of bins is a power of 2, so every group halves evenly.
        """
        merged_bin_ranges: list[tuple[int, int]] = []
        pending_ranges = [(0, len(n_candidates_per_bin))]
        while pending_ranges:
            start, stop = pending_ranges.pop()
            middle = (start + stop) // 2
            if (
                stop - start > 1
                and n_candidates_per_bin[start:middle].sum() >= middle - start
                and n_candidates_per_bin[middle:stop].sum() >= stop - middle
            ):
                pending_ranges += [(start, middle), (middle, stop)]
            elif stop - start > 1:
                merged_bin_ranges.append((start, stop))
        return sorted(merged_bin_ranges)

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_pool_edis(cls, edi_bin_mapping: EdiBinMapping, *, suite_size: int, pool_edis: np.ndarray) -> Self:
        """Return the bins of a suite of `suite_size` that is selected among candidates with the EDIs `pool_edis`.

        The bins hold no test problem counts; `with_test_problem_edis` adds those of a selected suite.

        Raises:
            ValueError: If `suite_size` gives the difficulty tiers no equal number of bins, or a number that is not a
                power of 2.
        """
        n_tier_bins = edi_bin_mapping.n_bins_per_tier(suite_size)
        if n_tier_bins & (n_tier_bins - 1):
            raise ValueError(
                f"Each difficulty tier needs a power of 2 of bins; a suite of {suite_size} gives it {n_tier_bins}."
            )
        else:
            bin_indices = edi_bin_mapping.bin_indices(pool_edis, suite_size=suite_size)
            n_candidates_per_bin = np.bincount(bin_indices, minlength=suite_size)
            merged_bin_ranges = [
                (tier_start + start, tier_start + stop)
                for tier_start in range(0, suite_size, n_tier_bins)
                for start, stop in cls._merge_tier_bins(n_candidates_per_bin[tier_start : tier_start + n_tier_bins])
            ]
            return cls(
                suite_size=suite_size,
                merged_bin_ranges=tuple(merged_bin_ranges),
                n_candidates_per_bin=tuple(n_candidates_per_bin.tolist()),
            )

    @classmethod
    def from_json_values(cls, json_values: dict[str, Any]) -> Self:
        """Return the bins that the output of `to_json_values` holds."""
        n_test_problems_per_bin = json_values["n_test_problems_per_bin"]
        return cls(
            suite_size=json_values["suite_size"],
            merged_bin_ranges=tuple((start, stop) for start, stop in json_values["merged_bin_ranges"]),
            n_candidates_per_bin=tuple(json_values["n_candidates_per_bin"]),
            n_test_problems_per_bin=tuple(n_test_problems_per_bin) if n_test_problems_per_bin is not None else None,
        )
