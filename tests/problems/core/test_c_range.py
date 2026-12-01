import pytest

from sunnbear._core.problems.core import CRange


@pytest.mark.parametrize("c_min, c_max", [(1.0, -1.0), (0.0, 0.0)])  # reversed and degenerate c-ranges
def test_c_range_rejects_ill_defined_range(c_min, c_max):
    with pytest.raises(ValueError, match="c_min < c_max"):
        CRange(c_min=c_min, c_max=c_max)
