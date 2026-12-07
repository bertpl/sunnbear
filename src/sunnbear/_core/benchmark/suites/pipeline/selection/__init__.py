"""This package selects the pipeline's suites: the most diverse candidates under quotas on groups of candidates.

Suite selection selects every benchmark suite of the pipeline with the parts below, so that every suite is selected by
the same objective in the same feature space:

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
- `select_diverse_problem_ids`, which selects the most diverse candidates of a `CandidatePool` by max-div under
  `ShareQuota`s, in `diverse_selection`;
- `compute_diversity_score`, which scores a set of candidates by the objective of `select_diverse_problem_ids`, in
  `diverse_selection`;
- `compute_search_iterations_per_worker`, which returns the budget of iterations of each max-div worker in 1 search
  of `select_diverse_problem_ids`, in `diverse_selection`.

This package imports nothing from the packages `state` and `stages` beside it, which import from this package.
"""

from .candidate_group import CandidateGroup, DifficultyTierCandidateGroup, FormulaCategoryCandidateGroup
from .candidate_pool import CandidatePool
from .count_quota import CountQuota
from .difficulty_tier import DifficultyTier
from .diverse_selection import compute_diversity_score, compute_search_iterations_per_worker, select_diverse_problem_ids
from .quota_fulfillment import QuotaFulfillment
from .share_quota import ShareQuota
