"""`CandidateValidationSettings` gives each check's setting in the unit that its field documents."""

import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuples
from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation import (
    CandidateValidationSettings,
    calibrate_c_range,
)


def test_the_settings_are_fixed():
    """The class takes no arguments, because its values are those of the checks."""
    # --- act / assert -----------------
    with pytest.raises(TypeError):
        CandidateValidationSettings(min_c_range_width=0.0)


def test_calibration_first_probes_the_abs_c_of_the_settings_and_caps_the_wider_side_at_their_ratio():
    """Calibration uses the values of `first_probed_abs_c` and `max_c_range_side_ratio`, which the settings compute from
    a grid index and from an exponent of 2."""
    # --- arrange ----------------------
    settings = CandidateValidationSettings()
    probed_c_values = []

    def xc_fun(x: float, c: float) -> float:
        probed_c_values.append(c)
        if c < 0.0:
            return x - 1e6 * c
        else:
            return x - c

    # --- act --------------------------
    c_range = calibrate_c_range(xc_fun, -1.0, 1.0, mc_tuples=MCTuples(u=[0.5, 0.5], v=[0.0005, 0.75]))

    # --- assert -----------------------
    assert min(abs(c) for c in probed_c_values if c != 0.0) == settings.first_probed_abs_c
    assert c_range.c_max / -c_range.c_min == pytest.approx(settings.max_c_range_side_ratio)
