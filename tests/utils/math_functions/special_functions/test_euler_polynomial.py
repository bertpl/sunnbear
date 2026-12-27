"""`scaled_euler_polynomial` agrees with mpmath in each of its regions, at their borders and next to its exact roots."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions.special_functions.euler_polynomial import (
    _dirichlet_beta_or_lambda,
    scaled_euler_polynomial,
)

# mpmath computes the reference values with this many decimal digits, enough to tell a root from a u that is 2^-130 away
# from it.
_MPMATH_DIGITS = 60


def _mpmath_scaled_euler_polynomial(u: mpmath.mpf, n: int) -> mpmath.mpf:
    """Return ``E_n(u)*pi^(n+1)/(4*n!)`` in mpmath."""
    return mpmath.eulerpoly(n, u) * mpmath.pi ** (n + 1) / (4 * mpmath.factorial(n))


@pytest.mark.parametrize("n", [0, 1, 2, 3, 5, 8, 21, 50, 101, 256, 513])
def test_scaled_euler_polynomial_agrees_with_mpmath(n):
    """The error stays within the documented bound, with a margin, from the middle to far beyond the outermost root."""
    # --- arrange ----------------------
    abs_offset_of_outermost_root = 0.12 * n
    abs_offset_where_far_region_starts = (1.2 * n + 5.0) / math.pi
    abs_offsets = [
        *(0.0, 1e-3, 0.3, 0.5 - 1e-9, 0.5, 0.5 + 1e-9, 1.4999),  # in the middle, and 1 step away from it
        *(abs_offset_of_outermost_root * factor for factor in (0.6, 0.97, 1.03, 2.0)),
        *(abs_offset_where_far_region_starts * factor for factor in (1.0 - 1e-9, 1.0 + 1e-9, 1.7)),
        *(2.0**10, 2.0**30),
    ]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for offset in (sign * abs_offset for abs_offset in abs_offsets for sign in (1.0, -1.0)):
            u = 0.5 + offset
            expected = _mpmath_scaled_euler_polynomial(mpmath.mpf(u), n)
            value = scaled_euler_polynomial(u, u - 0.5, n)
            if abs(expected) < 1e308:
                assert abs(value - expected) <= 3e-16 * (n + 4) * max(1, abs(expected)), u
            else:
                assert value == math.copysign(math.inf, expected), u


@pytest.mark.parametrize(
    "n, root, distance",
    [
        *((n, 0.5, distance) for n in (3, 5, 129) for distance in (2.0**-10, 2.0**-50, 2.0**-130)),
        *((n, 0.0, distance) for n in (2, 4, 128) for distance in (2.0**-10, 2.0**-50, 2.0**-130)),
        # no float lies within 2^-54 of 1
        *((n, 1.0, distance) for n in (2, 4, 128) for distance in (2.0**-10, 2.0**-50)),
    ],
)
def test_scaled_euler_polynomial_has_full_relative_precision_next_to_its_exact_roots(n, root, distance):
    """The value has a tiny relative error on both sides of the roots 1/2, 0 and 1, and is 0 at the root itself."""
    # --- act / assert -----------------
    assert scaled_euler_polynomial(root, root - 0.5, n) == 0.0
    for offset_from_root in (distance, -distance):
        value = scaled_euler_polynomial(root + offset_from_root, (root - 0.5) + offset_from_root, n)
        with mpmath.workdps(_MPMATH_DIGITS):
            expected = _mpmath_scaled_euler_polynomial(mpmath.mpf(root) + mpmath.mpf(offset_from_root), n)
            assert abs(value - expected) <= 1e-15 * abs(expected), offset_from_root


@pytest.mark.parametrize("s", range(1, 41))
def test_dirichlet_beta_or_lambda_agrees_with_mpmath(s):
    """Every constant of the tables, and the value 1.0 beyond them, is the exact value rounded to float64."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        if s % 2 == 1:
            expected = float(mpmath.dirichlet(s, [0, 1, 0, -1]))
        else:
            expected = float((1 - mpmath.mpf(2) ** -s) * mpmath.zeta(s))

    # --- act / assert -----------------
    assert _dirichlet_beta_or_lambda(s) == expected
