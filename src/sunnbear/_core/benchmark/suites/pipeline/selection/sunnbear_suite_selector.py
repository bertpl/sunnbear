"""`SunnbearSuiteSelector` is the base class of the selectors of the a-series and the b-series."""

from fractions import Fraction

from .candidate_group import DifficultyTierCandidateGroup
from .difficulty_tier import DifficultyTier
from .share_quota import ShareQuota
from .suite_selector import SuiteSelector


# ==================================================================================================
#  SunnbearSuiteSelector
# ==================================================================================================
class SunnbearSuiteSelector(SuiteSelector):
    """A `SunnbearSuiteSelector` selects the suites of the a-series or the b-series, under a quota per difficulty tier.

    Each difficulty tier holds exactly a quarter of every suite, so that each suite spreads its test problems evenly
    over the range of difficulties; a candidate counts toward the quota of its own difficulty tier.
    """

    quotas = tuple(
        ShareQuota.exactly(DifficultyTierCandidateGroup(tiers=(tier,)), Fraction(1, 4)) for tier in DifficultyTier
    )
