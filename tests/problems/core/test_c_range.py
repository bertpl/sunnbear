import pytest

from sunnbear._core.problems.core import CRange


# The first c-range is reversed, the second is degenerate.
@pytest.mark.parametrize("c_min, c_max", [(1.0, -1.0), (0.0, 0.0)])
def test_c_range_rejects_c_min_not_below_c_max(c_min, c_max):
    """A `CRange` whose `c_min` is not below its `c_max` raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="c_min < c_max"):
        CRange(c_min=c_min, c_max=c_max)
