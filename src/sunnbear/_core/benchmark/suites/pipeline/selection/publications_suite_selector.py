"""`PublicationsSuiteSelector` selects the benchmark suites of the pub-series, from the published test problems."""

from sunnbear._core.benchmark.suites.benchmark_suite import PUB_SERIES
from sunnbear._core.problems.catalog.c01_published_test_problems import PublishedTestProblems

from .candidate_group import FormulaCategoryCandidateGroup
from .candidate_pool import CandidatePool
from .suite_selector import SuiteSelector

# The pub-series holds only the published test problems, which form category 1.
_PUBLISHED_CANDIDATE_GROUP = FormulaCategoryCandidateGroup(category=PublishedTestProblems)


# ==================================================================================================
#  PublicationsSuiteSelector
# ==================================================================================================
class PublicationsSuiteSelector(SuiteSelector):
    """A `PublicationsSuiteSelector` selects the suites of the pub-series, only from the candidates of category 1.

    The series has no quotas, because category 1 holds too few candidates of the harder difficulty tiers to spread the
    series' largest suite evenly over all tiers. Its suites are selected independently of the a-series and the
    b-series, so they may share test problems with both.
    """

    series = PUB_SERIES

    @classmethod
    def build_series_candidate_pool(cls, candidate_pool: CandidatePool) -> CandidatePool:
        """Return the pool of the candidates whose formulas belong to category 1, the published test problems."""
        return candidate_pool.subset(_PUBLISHED_CANDIDATE_GROUP.member_ids(candidate_pool))
