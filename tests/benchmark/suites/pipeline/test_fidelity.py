"""Each `PipelineFidelity` characterizes with no more work than the member listed before it, and gives hours to
every built-in series."""

from itertools import pairwise

from sunnbear._core.benchmark.suites.benchmark_suite import BUILT_IN_SERIES
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity


def test_no_characterization_setting_increases_along_the_listed_members():
    """From each member to the next in the order that `PipelineFidelity` lists them, from the longest run to the
    shortest, no characterization setting increases, with the snuffled budget compared by its number of function
    samples."""
    # --- arrange / act ----------------
    characterization_values_per_fidelity = [
        (
            fidelity.characterization_settings.solver_mc_size,
            fidelity.characterization_settings.snuffled_mc_size,
            fidelity.characterization_settings.snuffled_budget.n_fun_samples,
        )
        for fidelity in PipelineFidelity
    ]

    # --- assert -----------------------
    for earlier_values, later_values in pairwise(characterization_values_per_fidelity):
        assert all(earlier >= later for earlier, later in zip(earlier_values, later_values, strict=True))


def test_each_fidelity_gives_hours_to_exactly_the_built_in_series():
    """The hours of suite selection of each fidelity are keyed by the `series_id` of each built-in series, and of no
    other series."""
    # --- act / assert -----------------
    for fidelity in PipelineFidelity:
        assert set(fidelity.selection_hours_per_series_id) == {series.series_id for series in BUILT_IN_SERIES}
