"""Each `PipelineFidelity` does no more work than the next higher one, in each of its settings, and gives hours to
every built-in series."""

from itertools import pairwise

from sunnbear._core.benchmark.suites.benchmark_suite import BUILT_IN_SERIES
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity


def test_no_setting_decreases_from_low_to_high():
    """From LOW to MEDIUM to HIGH, no setting decreases, with the snuffled budget compared by its number of function
    samples."""
    # --- arrange ----------------------
    fidelities_low_to_high = [PipelineFidelity.LOW, PipelineFidelity.MEDIUM, PipelineFidelity.HIGH]

    # --- act --------------------------
    setting_values_per_fidelity = [
        (
            fidelity.characterization_settings.solver_mc_size,
            fidelity.characterization_settings.snuffled_mc_size,
            fidelity.characterization_settings.snuffled_budget.n_fun_samples,
            *(fidelity.selection_hours_per_series_id[series.series_id] for series in BUILT_IN_SERIES),
        )
        for fidelity in fidelities_low_to_high
    ]

    # --- assert -----------------------
    assert set(fidelities_low_to_high) == set(PipelineFidelity)
    for lower_values, higher_values in pairwise(setting_values_per_fidelity):
        assert all(lower <= higher for lower, higher in zip(lower_values, higher_values, strict=True))


def test_each_fidelity_gives_hours_to_exactly_the_built_in_series():
    """The hours of suite selection of each fidelity are keyed by the `series_id` of each built-in series, and of no
    other series."""
    # --- act / assert -----------------
    for fidelity in PipelineFidelity:
        assert set(fidelity.selection_hours_per_series_id) == {series.series_id for series in BUILT_IN_SERIES}
