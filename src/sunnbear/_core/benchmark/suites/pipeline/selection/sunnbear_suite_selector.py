"""`SunnbearSuiteSelector` is the base class of the selectors of the a-series and the b-series.

Both series spread each suite over the range of difficulties with the suite's EDI bins, which `SuiteEdiBinInfo`
describes: a suite of size N holds 1 test problem in each of its N bins, where its pool allows.

Each of the 2 selectors defines the objective of its own series. Both objectives use the distance of
`SunnbearSuiteSelector.distance_cls`; the candidates' EDIs enter a selection only through the bins.
"""

from collections.abc import Callable, Mapping
from typing import ClassVar

import numpy as np
from max_div import Constraint

from .candidate_pool import CandidatePool
from .edi_bin_mapping import EdiBinMapping
from .formula_scaled_l1_distance import FormulaScaledL1Distance
from .search_timing import SearchTiming
from .suite_edi_bin_info import SuiteEdiBinInfo
from .suite_selection_details import SuiteSelectionDetails
from .suite_selector import SuiteSelector


# ==================================================================================================
#  SunnbearSuiteSelector
# ==================================================================================================
class SunnbearSuiteSelector(SuiteSelector):
    """A `SunnbearSuiteSelector` selects the suites of the a-series or the b-series, 1 test problem per EDI bin.

    Each suite is selected under the constraints of its `SuiteEdiBinInfo`, which `_build_bin_constraints` lists.

    Class attributes:
        distance_cls: The class that computes the distance between 2 test problems in the objective of both series. The
            selectors and `compute_distances` take the distance from this attribute.

            A change of `distance_cls` needs the same change in the 2 places that do not read this attribute:

            - `contrastive_distance_within_b_series` of the b-series, a numba function that calls
              `formula_scaled_l1_distance` directly;
            - `SuiteSeparationInfo`, which computes the suites' diversities with `FormulaScaledL1Distance` directly.
    """

    distance_cls: ClassVar[type[FormulaScaledL1Distance]] = FormulaScaledL1Distance

    def __init__(
        self,
        *,
        edi_bin_mapping: EdiBinMapping,
        seed: int,
        iterations_per_worker_by_suite_size: Mapping[int, int],
        on_search_start: Callable[[str, float], None] | None = None,
        on_search_finish: Callable[[SearchTiming], None] | None = None,
    ) -> None:
        """Create the selector; `edi_bin_mapping` gives the EDI bins of the pipeline run.

        `SuiteSelector.__init__` describes the other arguments.
        """
        super().__init__(
            seed=seed,
            iterations_per_worker_by_suite_size=iterations_per_worker_by_suite_size,
            on_search_start=on_search_start,
            on_search_finish=on_search_finish,
        )
        self.edi_bin_mapping = edi_bin_mapping

    # --------------------------------------------------------------------------
    #  Main API
    # --------------------------------------------------------------------------
    @classmethod
    def compute_distances(cls, candidate_pool: CandidatePool, other_candidate_pool: CandidatePool) -> np.ndarray:
        """Return the distances between the candidates of 2 pools, as the objectives of both series use them.

        Row `i` and column `j` hold the distance between candidate `i` of `candidate_pool` and candidate `j` of
        `other_candidate_pool`. The features of both pools must be scaled with the same scales, because a distance
        between features of different scales has no meaning.
        """
        return cls.distance_cls.compute_formula_scaled_l1_distances(candidate_pool, other_candidate_pool)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _select_suite_details(self, candidate_pool: CandidatePool, *, size: int) -> SuiteSelectionDetails:
        """Return the selection details of the series' suite of `size`, selected from `candidate_pool`.

        The suite is selected under the constraints of its EDI bins, and its diversity score is the score of its own
        test problems.
        """
        pool_bin_indices = self.edi_bin_mapping.compute_bin_indices(candidate_pool.edis, suite_size=size)
        edi_bin_info = SuiteEdiBinInfo.from_pool_bin_indices(suite_size=size, pool_bin_indices=pool_bin_indices)
        suite_test_problems = candidate_pool.subset(
            self.select_diverse_problem_ids(
                candidate_pool,
                selection_size=size,
                constraints=self._build_bin_constraints(edi_bin_info, pool_bin_indices),
            )
        )
        return self._build_suite_selection_details(
            suite_test_problems,
            edi_bin_info=edi_bin_info.with_n_test_problems_per_bin(
                self.edi_bin_mapping.compute_bin_indices(suite_test_problems.edis, suite_size=size)
            ),
        )

    @staticmethod
    def _build_bin_constraints(edi_bin_info: SuiteEdiBinInfo, pool_bin_indices: np.ndarray) -> list[Constraint]:
        """Return the max-div constraints of the bins `edi_bin_info`, on the rows of the search's candidates.

        `pool_bin_indices` holds the bin index of each candidate of the search, in the order of its rows, as the bins
        were built from them. The constraints are:

        - **1 per quota:**

          - a single bin holds exactly 1 selected candidate;
          - a merged bin holds exactly its quota;
          - a merged bin with fewer candidates than its quota, which is then a whole difficulty tier, holds all of
            them; the constraints then cannot all be met, so max-div fills the rest of the suite with candidates of
            other bins, beyond those bins' quotas;


        - **1 more per bin of a merged bin that holds candidates:** the bin holds at least 1 selected candidate, so
          that a merged bin cannot take its whole quota from 1 of its bins and skip another that holds candidates.

        The constraints of a merged bin and of its bins overlap, which max-div accepts. A bin without candidates gets
        no constraint, because max-div refuses a constraint on no candidates.
        """
        rows_per_bin: list[list[int]] = [[] for _ in range(edi_bin_info.suite_size)]
        for row, bin_index in enumerate(pool_bin_indices):
            rows_per_bin[bin_index].append(row)
        constraints = []
        for start, stop in edi_bin_info.list_bin_ranges_per_quota():
            quota = stop - start
            quota_rows = [row for bin_rows in rows_per_bin[start:stop] for row in bin_rows]
            if quota_rows:
                constraints.append(
                    Constraint(int_set=set(quota_rows), min_count=min(quota, len(quota_rows)), max_count=quota)
                )
            if quota > 1:
                constraints += [
                    Constraint(int_set=set(bin_rows), min_count=1, max_count=len(bin_rows))
                    for bin_rows in rows_per_bin[start:stop]
                    if bin_rows
                ]
        return constraints
