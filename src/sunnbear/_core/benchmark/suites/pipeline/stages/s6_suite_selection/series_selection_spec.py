"""`SeriesSelectionSpec` holds a series of benchmark suites with its candidate group and its quotas."""

from dataclasses import dataclass

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuiteSeries
from sunnbear._core.benchmark.suites.pipeline.selection import (
    CandidateGroup,
    DifficultyTier,
    DifficultyTierCandidateGroup,
    ShareQuota,
)


# ==================================================================================================
#  SeriesSelectionSpec
# ==================================================================================================
@dataclass(frozen=True)
class SeriesSelectionSpec:
    """A `SeriesSelectionSpec` holds a series of benchmark suites, with the candidate group and quotas of its suites.

    Attributes:
        candidate_group: Each suite of the series holds only members of this group; None allows every candidate.
        quotas: The quotas of every suite of the series; empty for a series without quotas.
    """

    series: BenchmarkSuiteSeries
    candidate_group: CandidateGroup | None = None
    quotas: tuple[ShareQuota, ...] = ()

    @property
    def largest_suite_tier_counts(self) -> dict[DifficultyTier, int]:
        """Return, per difficulty tier, the number of test problems of that tier that the largest suite must hold.

        A tier's count is the size of the largest suite times the `min_share` of a quota whose group holds only that
        tier, rounded down; with several such quotas, the largest of their counts. A tier that no such quota requires is
        left out.
        """
        largest_suite_size = max(self.series.sizes)
        tier_counts: dict[DifficultyTier, int] = {}
        for quota in self.quotas:
            if isinstance(quota.group, DifficultyTierCandidateGroup) and len(quota.group.tiers) == 1:
                (tier,) = quota.group.tiers
                count = quota.min_count_rounded_down(selection_size=largest_suite_size)
                if count > 0:
                    tier_counts[tier] = max(tier_counts.get(tier, 0), count)
        return tier_counts
