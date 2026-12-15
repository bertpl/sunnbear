"""The constant of `floats` has the value stated in its comment."""

from sunnbear._core.utils.floats import FLOAT64_EPS


def test_float64_eps_has_its_stated_value():
    """`FLOAT64_EPS` is 2^-52."""
    assert FLOAT64_EPS == 2.0**-52
