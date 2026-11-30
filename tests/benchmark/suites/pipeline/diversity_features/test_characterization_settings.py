"""`CharacterizationSettings` gives back the same settings from its JSON values, for every `PipelineFidelity`."""

import pytest

from sunnbear._core.benchmark.suites.pipeline.diversity_features import CharacterizationSettings
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity


@pytest.mark.parametrize("fidelity", list(PipelineFidelity), ids=lambda fidelity: fidelity.name)
def test_the_settings_read_back_from_their_json_values_equal_the_original(fidelity):
    """The settings of each fidelity, written as JSON values and read back, equal the original settings."""
    # --- arrange ----------------------
    settings = fidelity.characterization_settings

    # --- act --------------------------
    read_back_settings = CharacterizationSettings.from_json_values(settings.to_json_values())

    # --- assert -----------------------
    assert read_back_settings == settings
