"""These tests assert the name and version of `LZ3`, and that its arithmetic is counted."""

from sunnbear.solvers import LZ3
from tests.solvers.example_functions import cubic


def test_name_version_and_that_its_arithmetic_is_counted():
    """`LZ3` has name ``lz3`` and version 1, and its arithmetic is flop-counted."""
    # --- act --------------------------
    result = LZ3().solve(cubic, 1.0, 2.0, xtol=1e-6, max_fevals=40)

    # --- assert -----------------------
    assert (LZ3.name, LZ3.version) == ("lz3", 1)
    assert result.flop_counts.total_count() > 0
