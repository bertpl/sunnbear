"""`shifted_or_stretched_position_and_offsets` maps x onto the function's own axis, with full precision next to
each end of the domain."""

import math

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    shifted_or_stretched_position_and_offsets,
)
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position


@pytest.mark.parametrize("upper_end", [math.inf, 1.0])
@pytest.mark.parametrize("c", [0.07, -0.05, 0.0])
def test_shifted_or_stretched_position_and_offsets_keeps_the_ends_and_moves_the_root_by_c(upper_end, c):
    """`shifted_or_stretched_position_and_offsets` maps the root ``r + c`` to ``r``, keeps the domain's ends at least
    as far from the interval as at ``c = 0``, and its 3 values agree with each other."""
    # --- arrange ----------------------
    r = 0.3
    x_values = [0.1, 0.2, 0.3 + c, 0.45, 0.6]

    # --- act --------------------------
    positions = [shifted_or_stretched_position_and_offsets(x, c, r, upper_end) for x in x_values]
    u_at_root, _, offset_at_root = shifted_or_stretched_position_and_offsets(r + c, c, r, upper_end)

    # --- assert -----------------------
    assert u_at_root == pytest.approx(r, rel=1e-15)
    # r + c rounds to the nearest float, so offset is that rounding error, a fraction of a float, not exactly 0
    assert offset_at_root == pytest.approx(0.0, abs=1e-16)
    for x, (u, distance_to_upper_end, offset) in zip(x_values, positions, strict=True):
        assert u == pytest.approx(r + offset, rel=1e-14)
        assert distance_to_upper_end == pytest.approx(upper_end - u, rel=1e-14)
        if c > 0.0:
            assert u <= x  # the lower end stays at x = 0, so x lies no closer to it on the function's axis
        elif c < 0.0 and upper_end < math.inf:
            assert distance_to_upper_end <= upper_end - x  # the upper end stays at x = upper_end
        else:
            assert u == x - c


# Each case gives c, the upper end, an x-value next to 1 end, and which end: x is 1e-13 from the lower end, or 2^-40
# from the upper end.
_CASES_NEXT_TO_AN_END = [
    pytest.param(0.07, math.inf, 1e-13, "lower", id="stretched-next-to-the-lower-end"),
    pytest.param(-0.05, math.inf, -0.05 + 1e-13, "lower", id="shifted-next-to-the-lower-end"),
    pytest.param(0.07, 1.0, 1.0 - 2.0**-40, "upper", id="stretched-about-0-next-to-the-upper-end"),
    pytest.param(-0.05, 1.0, 1.0 - 2.0**-40, "upper", id="stretched-about-1-next-to-the-upper-end"),
]


@pytest.mark.parametrize("c, upper_end, x, end", _CASES_NEXT_TO_AN_END)
def test_shifted_or_stretched_position_and_offsets_keeps_full_precision_next_to_each_end(c, upper_end, x, end):
    """Next to the lower end, ``u`` is within 1e-14 of its exact value, relatively; next to a finite upper end, so is
    ``upper_end - u``."""
    # --- arrange ----------------------
    r = 0.3
    with mpmath.workdps(60):
        exact_u = mpmath_shifted_or_stretched_position(x, c, r, upper_end)
        if end == "lower":
            expected = float(exact_u)
        else:
            expected = float(upper_end - exact_u)

    # --- act --------------------------
    u, distance_to_upper_end, _ = shifted_or_stretched_position_and_offsets(x, c, r, upper_end)

    # --- assert -----------------------
    value = u if end == "lower" else distance_to_upper_end
    assert value == pytest.approx(expected, rel=1e-14)
