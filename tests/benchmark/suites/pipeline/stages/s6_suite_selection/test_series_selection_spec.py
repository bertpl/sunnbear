"""`SeriesSelectionSpec.largest_suite_tier_counts` gives, per tier, the number of test problems of that tier that the
series' largest suite must hold: the largest suite's size times the `min_share` of a quota whose group holds only that
tier, rounded down, leaving out a tier that no such quota requires."""

from fractions import Fraction

from sunnbear._core.benchmark.suites.benchmark_suite import SB_A_SERIES
from sunnbear._core.benchmark.suites.pipeline.selection import DifficultyTier, DifficultyTierCandidateGroup, ShareQuota
from sunnbear._core.benchmark.suites.pipeline.stages.s6_suite_selection import SeriesSelectionSpec


def test_the_tier_counts_follow_the_smallest_shares_of_the_quotas_of_1_tier():
    """Exactly a quarter of the largest suite must be of tier A and at least an eighth of tier B; the quota of tiers C
    and D together counts for neither tier, and the quota of tier D requires no test problem, so C and D are left
    out."""
    # --- arrange ----------------------
    spec = SeriesSelectionSpec(
        series=SB_A_SERIES,
        quotas=(
            ShareQuota.exactly(DifficultyTierCandidateGroup(tiers=(DifficultyTier.A,)), Fraction(1, 4)),
            ShareQuota.at_least(DifficultyTierCandidateGroup(tiers=(DifficultyTier.B,)), Fraction(1, 8)),
            ShareQuota.exactly(
                DifficultyTierCandidateGroup(tiers=(DifficultyTier.C, DifficultyTier.D)), Fraction(1, 2)
            ),
            ShareQuota(
                group=DifficultyTierCandidateGroup(tiers=(DifficultyTier.D,)),
                min_share=Fraction(0),
                max_share=Fraction(1, 2),
            ),
        ),
    )

    # --- act --------------------------
    tier_counts = spec.largest_suite_tier_counts

    # --- assert -----------------------
    largest_size = max(SB_A_SERIES.sizes)
    assert tier_counts == {DifficultyTier.A: largest_size // 4, DifficultyTier.B: largest_size // 8}
