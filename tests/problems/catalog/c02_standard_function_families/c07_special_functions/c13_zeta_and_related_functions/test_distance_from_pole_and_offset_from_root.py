"""`distance_from_pole_and_offset_from_root` maps x onto the axis of a zeta function, with full precision next to the
pole and next to the root."""

import math
from fractions import Fraction

import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c07_special_functions.c13_zeta_and_related_functions.distance_from_pole_and_offset_from_root import (  # noqa: E501
    distance_from_pole_and_offset_from_root,
)

# Each case gives d and c; 1 + d rounds in most of them, and the root lies below 1/2 for d = -0.7 and d = -1.
_D_AND_C = [
    pytest.param(0.3, 0.0, id="right-of-the-pole"),
    pytest.param(0.3, 0.07, id="right-of-the-pole-stretched"),
    pytest.param(0.3, -0.07, id="right-of-the-pole-shifted"),
    pytest.param(2.0**-20.5, 2.0**-23, id="next-to-the-pole-on-its-right-stretched"),
    pytest.param(-0.7, 0.0, id="left-of-the-pole"),
    pytest.param(-0.7, -0.07, id="left-of-the-pole-stretched"),
    pytest.param(-0.7, 0.07, id="left-of-the-pole-shifted"),
    pytest.param(-(2.0**-20.5), 2.0**-23, id="next-to-the-pole-on-its-left-shifted"),
    pytest.param(-1.0, 0.0, id="root-at-0"),
]


def _floats_around(x: float, n_floats: int) -> list[float]:
    """Return ``x`` and the `n_floats` floats on each side of it."""
    floats = [x]
    for direction in (-math.inf, math.inf):
        neighbor = x
        for _ in range(n_floats):
            neighbor = math.nextafter(neighbor, direction)
            floats.append(neighbor)
    return floats


@pytest.mark.parametrize("d, c", _D_AND_C)
def test_distance_and_offset_agree_with_exact_fractions(d, c):
    """Both values are within a relative error of 2e-15 of their exact values, at the floats next to the root, at x next
    to the pole, and elsewhere."""
    # --- arrange ----------------------
    x_values = _floats_around(1.0 + d + c, n_floats=5)
    x_values += [1.0 + math.copysign(2.0**-k, d) for k in (52, 40, 10, 1)]
    if c * d > 0.0:
        stretch_factor, shift = Fraction(d) / (Fraction(d) + Fraction(c)), Fraction(0)
    else:
        stretch_factor, shift = Fraction(1), Fraction(c)

    # --- act / assert -----------------
    for x in x_values:
        exact_distance_from_pole = (Fraction(x) - 1) * stretch_factor - shift
        exact_offset_from_root = exact_distance_from_pole - Fraction(d)
        distance_from_pole, offset_from_root = distance_from_pole_and_offset_from_root(x, c, d)
        assert distance_from_pole == pytest.approx(float(exact_distance_from_pole), rel=2e-15, abs=0.0), x
        assert offset_from_root == pytest.approx(float(exact_offset_from_root), rel=2e-15, abs=0.0), x
