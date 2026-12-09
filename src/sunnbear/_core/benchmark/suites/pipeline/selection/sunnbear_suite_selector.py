"""`SunnbearSuiteSelector` is the base class of the selectors of the a-series and the b-series.

Both series spread each suite over the range of difficulties with the suite's EDI bins, which `SuiteEdiBinInfo`
describes: a suite of size N holds 1 test problem in each of its N bins, where its pool allows.

Their objective is the geometric mean separation under the formula-scaled L1 distance of `FormulaScaledL1Distance`:
the L1 distance between the scaled feature vectors, made smaller for 2 test problems of related formulas. In the
scaled feature vectors, every feature block has a mean pairwise L1 distance of 1.

A selected candidate's separation is its distance to the nearest other selected candidate. The candidates' EDIs enter
a selection only through the bins.

The geometric mean weighs every selected candidate's separation equally. A statistic that weighs the smallest
separations more would let the bins whose candidates lie closest together decide the selection.
"""

from collections.abc import Callable, Collection, Sequence

import numpy as np
from max_div import Constraint, MaxDivProblem
from max_div.metrics import DiversityMetric

from sunnbear._core.problems.core import ProblemId

from .candidate_pool import CandidatePool
from .edi_bin_mapping import EdiBinMapping
from .formula_scaled_l1_distance import FormulaScaledL1Distance
from .suite_edi_bin_info import SuiteEdiBinInfo
from .suite_selection_details import SuiteSelectionDetails
from .suite_selector import SuiteSelector
from .suite_separation_info import SuiteSeparationInfo


# ==================================================================================================
#  SunnbearSuiteSelector
# ==================================================================================================
class SunnbearSuiteSelector(SuiteSelector):
    """A `SunnbearSuiteSelector` selects the suites of the a-series or the b-series, 1 test problem per EDI bin.

    Each suite is selected under the constraints of its `SuiteEdiBinInfo`, which `_build_bin_constraints` lists.
    """

    def __init__(
        self,
        *,
        edi_bin_mapping: EdiBinMapping,
        seed: int,
        iterations_per_candidate: int,
        on_search_finish: Callable[[int], None] | None = None,
    ) -> None:
        """Create the selector; `edi_bin_mapping` gives the EDI bins of the pipeline run.

        `SuiteSelector.__init__` describes the other arguments.
        """
        super().__init__(
            seed=seed, iterations_per_candidate=iterations_per_candidate, on_search_finish=on_search_finish
        )
        self.edi_bin_mapping = edi_bin_mapping

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _select_suite_details(
        self, candidate_pool: CandidatePool, *, size: int, required_problem_ids: Collection[ProblemId] = ()
    ) -> SuiteSelectionDetails:
        """Return the selection details of the series' suite of `size`, selected from `candidate_pool`.

        The selection also holds every candidate of `required_problem_ids`. The suite holds only the selected
        candidates that are not required, and its bins and their constraints count only those candidates. The suite's
        diversity score is the score of its own test problems.
        """
        required_problem_id_set = set(required_problem_ids)
        non_required_pool = candidate_pool.subset(
            [
                problem_id
                for problem_id in candidate_pool.feature_matrix.problem_ids
                if problem_id not in required_problem_id_set
            ]
        )
        row_index_by_problem_id = candidate_pool.feature_matrix.row_index_by_problem_id
        non_required_rows = [
            row_index_by_problem_id[problem_id] for problem_id in non_required_pool.feature_matrix.problem_ids
        ]
        non_required_bin_indices = self.edi_bin_mapping.compute_bin_indices(non_required_pool.edis, suite_size=size)
        edi_bin_info = SuiteEdiBinInfo.from_pool_bin_indices(suite_size=size, pool_bin_indices=non_required_bin_indices)
        selected_problem_ids = self.select_diverse_problem_ids(
            candidate_pool,
            selection_size=size,
            constraints=self._build_bin_constraints(
                edi_bin_info, pool_bin_indices=non_required_bin_indices, pool_rows=non_required_rows
            ),
            required_problem_ids=required_problem_id_set,
        )
        suite_test_problems = candidate_pool.subset(
            [problem_id for problem_id in selected_problem_ids if problem_id not in required_problem_id_set]
        )
        return SuiteSelectionDetails(
            benchmark_suite=self.series.create_suite(suite_test_problems.feature_matrix.problem_ids),
            diversity=self.compute_diversity_score(suite_test_problems),
            edi_bin_info=edi_bin_info.with_n_test_problems_per_bin(
                self.edi_bin_mapping.compute_bin_indices(suite_test_problems.edis, suite_size=size)
            ),
            separation_info=SuiteSeparationInfo.from_candidate_pool(suite_test_problems),
        )

    @staticmethod
    def _build_bin_constraints(
        edi_bin_info: SuiteEdiBinInfo, *, pool_bin_indices: np.ndarray, pool_rows: Sequence[int]
    ) -> list[Constraint]:
        """Return the max-div constraints of the bins `edi_bin_info`, on the rows of the search's candidates.

        `pool_bin_indices` and `pool_rows` hold, for each candidate of the bins' pool, its bin index and its row among
        the search's candidates. The constraints are:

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
        for row, bin_index in zip(pool_rows, pool_bin_indices, strict=True):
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

    @staticmethod
    def _build_max_div_problem(
        candidate_pool: CandidatePool, *, k: int, constraints: Sequence[Constraint]
    ) -> MaxDivProblem:
        """Return the max-div problem of selecting `k` candidates of `candidate_pool` under `constraints`.

        The problem holds the objective of this module, and max-div receives the vectors of
        `FormulaScaledL1Distance.build_max_div_vectors`.
        """
        return MaxDivProblem.new(
            # max-div takes float32 vectors; the lost precision does not affect the output, which holds the selected
            # candidates, not their vectors.
            FormulaScaledL1Distance.build_max_div_vectors(candidate_pool),
            k=k,
            distance_metric=FormulaScaledL1Distance.build_max_div_metric(candidate_pool),
            diversity_metric=DiversityMetric.geomean_separation(),
            constraints=list(constraints),
        )
