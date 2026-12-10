"""`SearchTiming` records how long 1 max-div search of suite selection took, against its estimated time."""

from dataclasses import dataclass


# ==================================================================================================
#  SearchTiming
# ==================================================================================================
@dataclass(frozen=True)
class SearchTiming:
    """A `SearchTiming` records 1 search of suite selection: its size, its budget, and its measured and modeled time.

    It describes how a run went, not what it selected, so it never enters the build details, which stay the same for
    every run of 1 commit.

    Attributes:
        suite_name: The name of the suite that the search selected, such as ``sb-1024a``.
        n_candidates: The number of candidates of the search.
        n_workers: The number of max-div workers of the search.
        iterations_per_worker: The iterations of each worker.
        measured_sec: The wall-clock seconds of the search, its setup included.
        modeled_sec: The search's seconds, as estimated by the selector class's `SearchTimeEstimator`.
    """

    suite_name: str
    n_candidates: int
    n_workers: int
    iterations_per_worker: int
    measured_sec: float
    modeled_sec: float

    def format_summary(self) -> str:
        """Return the search's timing as 1 line of text."""
        return (
            f"{self.suite_name}: {self.n_candidates} candidates, {self.n_workers} workers, "
            f"{self.iterations_per_worker} iterations per worker, "
            f"{self.measured_sec:.0f} s measured, {self.modeled_sec:.0f} s modeled"
        )
