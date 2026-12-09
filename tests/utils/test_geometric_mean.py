"""These tests check `compute_geometric_mean`, which gives 0 as soon as 1 value is 0."""

import pytest

from sunnbear._core.utils.geometric_mean import compute_geometric_mean


@pytest.mark.parametrize(
    "values, geometric_mean_expected",
    [
        pytest.param([4.0], 4.0, id="1_value"),
        pytest.param([1.0, 2.0, 4.0], 2.0, id="3_values"),
        pytest.param([1.0, 0.0, 4.0], 0.0, id="a_value_of_0"),
    ],
)
def test_the_geometric_mean_is_the_nth_root_of_the_product_and_0_with_a_value_of_0(values, geometric_mean_expected):
    """The geometric mean of n positive values is the n-th root of their product, and a value of 0 makes it 0."""
    # --- act / assert -----------------
    assert compute_geometric_mean(values) == pytest.approx(geometric_mean_expected, rel=1e-12)
