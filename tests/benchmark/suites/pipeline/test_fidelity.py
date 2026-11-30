"""Each `PipelineFidelity` does no more work than the next higher one, in each of its settings."""

from itertools import pairwise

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
            fidelity.selection_sec_per_candidate,
        )
        for fidelity in fidelities_low_to_high
    ]

    # --- assert -----------------------
    assert set(fidelities_low_to_high) == set(PipelineFidelity)
    assert all(
        all(lower <= higher for lower, higher in zip(lower_values, higher_values, strict=True))
        for lower_values, higher_values in pairwise(setting_values_per_fidelity)
    )
