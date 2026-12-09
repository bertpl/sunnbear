"""`SunnbearBSuiteSelector` selects the benchmark suites of the b-series, disjoint from the a-series."""

from collections.abc import Callable, Sequence

from sunnbear._core.benchmark.suites.benchmark_suite import SB_B_SERIES, BenchmarkSuite

from .candidate_pool import CandidatePool
from .edi_bin_mapping import EdiBinMapping
from .suite_selection_details import SuiteSelectionDetails
from .sunnbear_suite_selector import SunnbearSuiteSelector


# ==================================================================================================
#  SunnbearBSuiteSelector
# ==================================================================================================
class SunnbearBSuiteSelector(SunnbearSuiteSelector):
    """A `SunnbearBSuiteSelector` selects the suites of the b-series, disjoint from the suites of the a-series.

    The selector selects the suites of the b-series from the largest down:

    - the largest suite comes from a selection, from all candidates, of twice its size that must hold the a-series
      suite of the same size; the b-series' suite is the half of that selection outside the a-series' suite, so it is
      diversified with respect to the a-series' suite and diverse in itself;
    - each smaller suite lies inside the next larger suite of the b-series, so the 2 series share no test problem at
      any size.

    A suite of the b-series has the bins of the a-series suite of the same size, because both selectors read the same
    `EdiBinMapping`. Its merged bins are its own: they follow from the candidates that the a-series' suite leaves.

    Where a difficulty tier has too few candidates for the largest suites of both series, the a-series' suite, which
    is selected first, takes a quarter of its test problems from that tier, and the b-series' suite gets the tier's
    other candidates. max-div then fills the b-series' suite with candidates of other tiers.
    """

    series = SB_B_SERIES

    def __init__(
        self,
        *,
        a_series_suites: Sequence[BenchmarkSuite],
        edi_bin_mapping: EdiBinMapping,
        seed: int,
        iterations_per_candidate: int,
        on_search_finish: Callable[[int], None] | None = None,
    ) -> None:
        """Create the selector for a pipeline run whose a-series suites are `a_series_suites`.

        `a_series_suites` must hold the a-series suite of each `largest_suite_size` passed to `select_suite_details`,
        which raises `KeyError` otherwise. `SunnbearSuiteSelector.__init__` describes the other arguments.
        """
        super().__init__(
            edi_bin_mapping=edi_bin_mapping,
            seed=seed,
            iterations_per_candidate=iterations_per_candidate,
            on_search_finish=on_search_finish,
        )
        self.a_series_suite_by_size = {len(suite.problem_ids): suite for suite in a_series_suites}

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _select_largest_suite_details(
        self, series_candidate_pool: CandidatePool, *, size: int
    ) -> SuiteSelectionDetails:
        """Return the selection details of the largest suite of the b-series, selected as the class docstring describes.

        Raises:
            KeyError: If the a-series has no suite of `size`.
        """
        return self._select_suite_details(
            series_candidate_pool, size=size, required_problem_ids=self.a_series_suite_by_size[size].problem_ids
        )
