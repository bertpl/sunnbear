"""Each `PipelineFidelity` characterizes with no more work than the member listed before it, and gives hours to
every built-in series."""

from itertools import pairwise

from sunnbear._core.benchmark.suites.benchmark_suite import BUILT_IN_SERIES
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity


def test_no_characterization_setting_increases_along_the_listed_members():
    """No characterization setting increases from each member to the next in `PipelineFidelity`'s order, with the
    snuffled budget compared by its number of function samples, and between 2 members with the same characterization
    settings, the total hours of suite selection do not increase."""
    # --- arrange / act ----------------
    characterization_values_per_fidelity = [
        (
            fidelity.characterization_settings.solver_mc_size,
            fidelity.characterization_settings.snuffled_mc_size,
            fidelity.characterization_settings.snuffled_budget.n_fun_samples,
        )
        for fidelity in PipelineFidelity
    ]
    total_selection_hours_per_fidelity = [
        sum(fidelity.selection_hours_per_series_id.values()) for fidelity in PipelineFidelity
    ]

    # --- assert -----------------------
    for (earlier_values, earlier_hours), (later_values, later_hours) in pairwise(
        zip(characterization_values_per_fidelity, total_selection_hours_per_fidelity, strict=True)
    ):
        assert all(earlier >= later for earlier, later in zip(earlier_values, later_values, strict=True))
        if earlier_values == later_values:
            assert earlier_hours >= later_hours


def test_each_fidelity_gives_hours_to_exactly_the_built_in_series():
    """The hours of suite selection of each fidelity are keyed by the `series_id` of each built-in series, and of no
    other series."""
    # --- act / assert -----------------
    for fidelity in PipelineFidelity:
        assert set(fidelity.selection_hours_per_series_id) == {series.series_id for series in BUILT_IN_SERIES}
