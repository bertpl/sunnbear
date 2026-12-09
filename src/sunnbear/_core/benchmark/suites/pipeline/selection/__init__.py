"""This package selects the pipeline's suites: the most diverse candidates under quotas on groups of candidates.

Suite selection selects every benchmark suite of the pipeline with the parts below:

- `DifficultyTier`, which buckets a candidate by its empirical difficulty index (EDI), in `difficulty_tier`;
- `CandidatePool`, the input candidates of a selection, in `candidate_pool`;
- `CandidateGroup`, a labeled group of candidates for a quota, in `candidate_group`, with its kinds:
  - `DifficultyTierCandidateGroup`, the candidates of some difficulty tiers;
  - `FormulaCategoryCandidateGroup`, the candidates whose formulas lie below 1 formula category;
- `ShareQuota`, the smallest and the largest share of a selection that a group may hold, as a stage declares it, in
  `share_quota`;
- `CountQuota`, a `ShareQuota` turned into the smallest and the largest count of 1 selection, in `count_quota`;
- `QuotaFulfillment`, which records a quota's smallest and largest count and the number of selected candidates that
  count toward it, in `quota_fulfillment`;
- `SuiteSelectionDetails`, which records how 1 suite was selected, in `suite_selection_details`;
- `SuiteSelector`, the base class of the selectors, which each select the suites of 1 series by max-div, in
  `suite_selector`, with its subclasses:
  - `SunnbearSuiteSelector`, the base class of the selectors of the a-series and the b-series, with a quota per
    difficulty tier, in `sunnbear_suite_selector`;
  - `SunnbearASuiteSelector`, for the a-series, in `sunnbear_a_suite_selector`;
  - `SunnbearBSuiteSelector`, for the b-series, which shares no test problem with the a-series, in
    `sunnbear_b_suite_selector`;
  - `PublicationsSuiteSelector`, for the pub-series, which holds only published test problems, in
    `publications_suite_selector`.

This package imports nothing from the packages `state` and `stages` beside it, which import from this package.
"""

from .candidate_group import CandidateGroup, DifficultyTierCandidateGroup, FormulaCategoryCandidateGroup
from .candidate_pool import CandidatePool
from .count_quota import CountQuota
from .difficulty_tier import DifficultyTier
from .publications_suite_selector import PublicationsSuiteSelector
from .quota_fulfillment import QuotaFulfillment
from .share_quota import ShareQuota
from .suite_selection_details import SuiteSelectionDetails
from .suite_selector import SuiteSelector
from .sunnbear_a_suite_selector import SunnbearASuiteSelector
from .sunnbear_b_suite_selector import SunnbearBSuiteSelector
from .sunnbear_suite_selector import SunnbearSuiteSelector
