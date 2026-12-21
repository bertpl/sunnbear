"""These tests assert the name and version of `LZ2`, and that its arithmetic is counted."""

from sunnbear.solvers import LZ2
from tests.solvers.example_functions import cubic


def test_name_version_and_that_its_arithmetic_is_counted():
    """`LZ2` has name ``lz2`` and version 1, and its arithmetic is flop-counted."""
    # --- act --------------------------
    result = LZ2().solve(cubic, 1.0, 2.0, xtol=1e-6, max_fevals=40)

    # --- assert -----------------------
    assert (LZ2.name, LZ2.version) == ("lz2", 1)
    assert result.flop_counts.total_count() > 0
