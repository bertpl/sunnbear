"""The helpers that every density formula shares map x onto the density's own axis and compute the signed offset
from the root, log(y/r) and the difference of 2 densities with full precision, also at and past an end of the
support."""

import math

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    HIGHEST_DENSITY_VALUE,
    density_difference,
    density_difference_off_support,
    domain_aware_position_and_offsets,
    log_position_ratio,
    offset_from_root,
    power_limit_at_end,
)


@pytest.mark.parametrize("r, c", [(0.1, -0.07), (-31.6, 0.05), (2.5, 1e-17), (-0.3, 0.29999), (100.0, -250.0)])
@pytest.mark.parametrize("n_floats_from_root", [-3, -1, 0, 1, 3, 10_000])
def test_offset_from_root_is_the_exact_offset_rounded_once(r, c, n_floats_from_root):
    """`offset_from_root` equals ``x - c - r`` computed exactly and rounded once, at x-values a few floats from the
    root ``r + c``, also where ``|r + c|`` is smaller than ``|r|``."""
    # --- arrange ----------------------
    x = r + c
    step = math.inf if n_floats_from_root > 0 else -math.inf
    for _ in range(abs(n_floats_from_root)):
        x = math.nextafter(x, step)
    with mpmath.workdps(60):
        expected = float(mpmath.mpf(x) - mpmath.mpf(c) - mpmath.mpf(r))

    # --- act --------------------------
    value = offset_from_root(x, c, r)

    # --- assert -----------------------
    assert value == expected


@pytest.mark.parametrize(
    "log_density_at_root, log_density", [(-2.0, -2.0 + 1e-12), (-2.0, -2.5), (-700.0, -0.5), (-1.0, -3.0)]
)
def test_density_difference_agrees_with_the_exact_difference(log_density_at_root, log_density):
    """`density_difference` is within 1e-14 of ``p(y) - p(r)``, relatively, for a log-ratio next to 0, below log(2),
    and above it, where it subtracts the 2 values."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath.exp(mpmath.mpf(log_density)) - mpmath.exp(mpmath.mpf(log_density_at_root)))

    # --- act --------------------------
    value = density_difference(log_density_at_root, log_density, log_density - log_density_at_root)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-14, abs=0.0)


@pytest.mark.parametrize("upper_end", [math.inf, 1.0])
@pytest.mark.parametrize("c", [0.07, -0.05, 0.0])
def test_domain_aware_position_and_offsets_keeps_the_ends_and_moves_the_root_by_c(upper_end, c):
    """`domain_aware_position_and_offsets` maps the root ``r + c`` to ``r``, keeps the support's ends at least as far
    from the interval as at ``c = 0``, and its 3 values agree with each other."""
    # --- arrange ----------------------
    r = 0.3
    x_values = [0.1, 0.2, 0.3 + c, 0.45, 0.6]

    # --- act --------------------------
    positions = [domain_aware_position_and_offsets(x, c, r, upper_end) for x in x_values]
    y_at_root, _, u_at_root = domain_aware_position_and_offsets(r + c, c, r, upper_end)

    # --- assert -----------------------
    assert y_at_root == pytest.approx(r, rel=1e-15)
    # r + c rounds to the nearest float, so u is that rounding error, a fraction of a float, not exactly 0
    assert u_at_root == pytest.approx(0.0, abs=1e-16)
    for x, (y, distance_to_upper_end, u) in zip(x_values, positions, strict=True):
        assert y == pytest.approx(r + u, rel=1e-14)
        assert distance_to_upper_end == pytest.approx(upper_end - y, rel=1e-14)
        if c > 0.0:
            assert y <= x  # the lower end stays at x = 0, so x lies no closer to it on the density's axis
        elif c < 0.0 and upper_end < math.inf:
            assert distance_to_upper_end <= upper_end - x  # the upper end stays at x = upper_end
        else:
            assert y == x - c


# Each case gives c, the upper end, an x-value next to 1 end, and which end: x is 1e-13 from the lower end, or 2^-40
# from the upper end.
_CASES_NEXT_TO_AN_END = [
    pytest.param(0.07, math.inf, 1e-13, "lower", id="stretched-next-to-the-lower-end"),
    pytest.param(-0.05, math.inf, -0.05 + 1e-13, "lower", id="shifted-next-to-the-lower-end"),
    pytest.param(0.07, 1.0, 1.0 - 2.0**-40, "upper", id="stretched-about-0-next-to-the-upper-end"),
    pytest.param(-0.05, 1.0, 1.0 - 2.0**-40, "upper", id="stretched-about-1-next-to-the-upper-end"),
]


@pytest.mark.parametrize("c, upper_end, x, end", _CASES_NEXT_TO_AN_END)
def test_domain_aware_position_and_offsets_keeps_full_precision_next_to_each_end(c, upper_end, x, end):
    """Next to the lower end, ``y`` is within 1e-14 of its exact value, relatively; next to a finite upper end, so is
    ``upper_end - y``."""
    # --- arrange ----------------------
    r = 0.3
    with mpmath.workdps(60):
        mp_x, mp_c, mp_r = mpmath.mpf(x), mpmath.mpf(c), mpmath.mpf(r)
        if c > 0.0:
            exact_y = mp_x * mp_r / (mp_r + mp_c)
        elif upper_end < math.inf:
            exact_y = 1 - (1 - mp_x) * (1 - mp_r) / (1 - mp_r - mp_c)
        else:
            exact_y = mp_x - mp_c
        expected = float(exact_y) if end == "lower" else float(upper_end - exact_y)

    # --- act --------------------------
    y, distance_to_upper_end, _ = domain_aware_position_and_offsets(x, c, r, upper_end)

    # --- assert -----------------------
    value = y if end == "lower" else distance_to_upper_end
    assert value == pytest.approx(expected, rel=1e-14)


@pytest.mark.parametrize("u", [1e-12, -0.1, 0.4, 2.0, -0.9])
def test_log_position_ratio_agrees_with_the_exact_logarithm(u):
    """`log_position_ratio` is within 1e-14 of ``log(y/r)``, relatively, next to the root and far from it."""
    # --- arrange ----------------------
    r = 1.0
    y = r + u
    with mpmath.workdps(40):
        expected = float(mpmath.log(mpmath.mpf(y) / r))

    # --- act / assert -----------------
    assert log_position_ratio(y, u, r) == pytest.approx(expected, rel=1e-14)


def test_density_difference_caps_a_pole():
    """Next to a pole, `density_difference` takes ``p(y)`` as `HIGHEST_DENSITY_VALUE`, so it stays finite."""
    # --- act / assert -----------------
    assert density_difference(-1.0, 1000.0, 1001.0) == HIGHEST_DENSITY_VALUE - math.exp(-1.0)


@pytest.mark.parametrize(
    "is_at_end, exponent_at_end, expected_density",
    [(True, -0.5, HIGHEST_DENSITY_VALUE), (True, 0.0, 1.0), (True, 2.0, 0.0), (False, -0.5, 0.0)],
)
def test_density_difference_off_support_takes_the_limit_at_the_end_and_0_past_it(
    is_at_end, exponent_at_end, expected_density
):
    """At the support's end, ``p`` is its limit from inside, a pole capped at `HIGHEST_DENSITY_VALUE`; past it, 0."""
    # --- act --------------------------
    value = density_difference_off_support(is_at_end, power_limit_at_end(exponent_at_end), -1.0)

    # --- assert -----------------------
    assert value == expected_density - math.exp(-1.0)
