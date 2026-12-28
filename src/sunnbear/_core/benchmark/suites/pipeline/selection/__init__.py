"""This package selects the pipeline's suites: the most diverse candidates of each series, by max-div.

Suite selection selects every benchmark suite of the pipeline with the parts below:

- `DifficultyTier`, which buckets a candidate by its empirical difficulty index (EDI), in `difficulty_tier`;
- `CandidatePool`, the input candidates of a selection, in `candidate_pool`;
- `EdiBinMapping`, which gives the EDI bins of a pipeline run's suites, for every suite size, in `edi_bin_mapping`;
- `SuiteEdiBinInfo`, the EDI bins of 1 suite, with its merged bins and the candidates and test problems per bin, in
  `suite_edi_bin_info`;
- `FormulaScaledL1Distance`, the L1 distance between 2 test problems' features, made smaller for related formulas, in
  `formula_scaled_l1_distance`;
- `SuiteSeparationInfo`, each test problem's distance to the nearest other one of a suite, and the suite's diversities,
  in `suite_separation_info`;
- `SuiteSelectionDetails`, which records how 1 suite was selected, in `suite_selection_details`;
- `SearchTimeEstimator`, which estimates how long a search of 1 selector class takes, from the
  `SearchTimeConstants` measured for each suite size, in `search_time_estimator`;
- `SearchTiming`, the measured and modeled time of 1 search, in `search_timing`;
- `SuiteSelector`, the base class of the selectors, which each select the suites of 1 series by max-div, in
  `suite_selector`, with its subclasses:
  - `SunnbearSuiteSelector`, the base class of the selectors of the a-series and the b-series, with 1 test problem
    per EDI bin, in `sunnbear_suite_selector`, with its subclasses:
    - `SunnbearASuiteSelector`, for the a-series, in `sunnbear_a_suite_selector`;
    - `SunnbearBSuiteSelector`, for the b-series, which shares no test problem with the a-series, in
      `sunnbear_b_suite_selector`;
  - `PublicationsSuiteSelector`, for the pub-series, which holds only published test problems, in
    `publications_suite_selector`.

This package imports nothing from the packages `state` and `stages` beside it, which import from this package.
"""

from .candidate_pool import CandidatePool
from .difficulty_tier import DifficultyTier
from .edi_bin_mapping import EdiBinMapping
from .formula_scaled_l1_distance import FormulaScaledL1Distance
from .publications_suite_selector import PublicationsSuiteSelector
from .search_time_estimator import SearchTimeConstants, SearchTimeConstantsByPoolSize, SearchTimeEstimator
from .search_timing import SearchTiming
from .suite_edi_bin_info import SuiteEdiBinInfo
from .suite_selection_details import SuiteSelectionDetails
from .suite_selector import SuiteSelector
from .suite_separation_info import SuiteSeparationInfo
from .sunnbear_a_suite_selector import SunnbearASuiteSelector
from .sunnbear_b_suite_selector import SunnbearBSuiteSelector
from .sunnbear_suite_selector import SunnbearSuiteSelector
