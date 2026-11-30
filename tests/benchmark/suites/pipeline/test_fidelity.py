"""Each `PipelineFidelity` does no more work than the next higher one, in each of its settings."""

from itertools import pairwise

from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity


def test_each_setting_grows_from_low_to_high():
    """From LOW to MEDIUM to HIGH, no setting decreases: the 2 tuple set sizes, the snuffled budget's samples of f,
    and suite selection's time per candidate."""
    # --- arrange ----------------------
    ordered = [PipelineFidelity.LOW, PipelineFidelity.MEDIUM, PipelineFidelity.HIGH]

    # --- act --------------------------
    settings = [
        (
            fidelity.characterization_settings.solver_mc_size,
            fidelity.characterization_settings.snuffled_mc_size,
            fidelity.characterization_settings.snuffled_budget.n_fun_samples,
            fidelity.selection_sec_per_candidate,
        )
        for fidelity in ordered
    ]

    # --- assert -----------------------
    assert set(ordered) == set(PipelineFidelity)
    assert all(
        all(lower <= higher for lower, higher in zip(lower_settings, higher_settings, strict=True))
        for lower_settings, higher_settings in pairwise(settings)
    )
