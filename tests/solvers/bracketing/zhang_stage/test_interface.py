"""These tests assert the following about `ZhangStage`:

- its name and version;
- that the arithmetic of every variant is counted;
- that it rejects an unknown variant.
"""

import pytest

from sunnbear.solvers import ZhangStage, ZhangStageVariant
from tests.solvers.example_functions import cubic


def test_an_unknown_variant_is_rejected():
    """A value that is not a `ZhangStageVariant` raises a `ValueError` that names it."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="'zhang'"):
        ZhangStage(variant="zhang")  # ty: ignore[invalid-argument-type] — the test passes a wrong value


@pytest.mark.parametrize("variant", ZhangStageVariant)
def test_name_version_and_that_its_arithmetic_is_counted(variant):
    """`ZhangStage` has name ``zhang_stage`` and version 1, and the arithmetic of each variant is flop-counted."""
    # --- act --------------------------
    result = ZhangStage(variant=variant).solve(cubic, 1.0, 2.0, xtol=1e-6, max_fevals=40)

    # --- assert -----------------------
    assert (ZhangStage.name, ZhangStage.version) == ("zhang_stage", 1)
    assert result.flop_counts.DIV > 0
