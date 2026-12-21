"""These tests assert the name and version of `LZ4`, and that its arithmetic is counted."""

from sunnbear.solvers import LZ4
from tests.solvers.example_functions import cubic


def test_name_version_and_that_its_arithmetic_is_counted():
    """`LZ4` has name ``lz4`` and version 1, and its arithmetic is flop-counted."""
    # --- act --------------------------
    result = LZ4().solve(cubic, 1.0, 2.0, xtol=1e-6, max_fevals=40)

    # --- assert -----------------------
    assert (LZ4.name, LZ4.version) == ("lz4", 1)
    assert result.flop_counts.total_count() > 0
