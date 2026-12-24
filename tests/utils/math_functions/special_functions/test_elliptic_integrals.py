import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    incomplete_elliptic_integral_first_kind_difference,
    incomplete_elliptic_integral_second_kind_difference,
)

# A difference with |u| down to 2^-50 cancels about 15 digits of the 2 values, and up to 12 more at a flat point of the
# integral of the second kind; m = 1 - m1 needs 24 digits to hold an m1 of 1e-24.
_MPMATH_DIGITS = 80
_N_RANDOM_ARGUMENTS = 150

_FUNCTIONS = [
    pytest.param(incomplete_elliptic_integral_first_kind_difference, mpmath.ellipf, id="first-kind"),
    pytest.param(incomplete_elliptic_integral_second_kind_difference, mpmath.ellipe, id="second-kind"),
]


# Each entry draws an angle phi: at a step or flat point, next to it, halfway between 2 of them, or anywhere on 2
# periods.
_PHI_DRAWS = {
    "at pi/2": lambda rng: 0.5 * math.pi,
    "next to pi/2": lambda rng: 0.5 * math.pi + rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-30.0, 0.0),
    "at 0": lambda rng: 0.0,
    "anywhere": lambda rng: rng.uniform(-math.pi, math.pi),
}


@pytest.mark.parametrize("function, mpmath_function", _FUNCTIONS)
@pytest.mark.parametrize("phi_draw_name", list(_PHI_DRAWS))
@pytest.mark.parametrize("log2_u_low, log2_u_high", [(-50.0, -20.0), (-20.0, -2.0), (-2.0, 4.0)])
def test_difference_keeps_its_relative_accuracy(function, mpmath_function, phi_draw_name, log2_u_low, log2_u_high):
    """Each difference is within 1e-14 of mpmath's, relatively, plus the effect of rounding ``phi + u`` to float64, for
    ``m1`` from 1e-24 to 0.9 and offsets from many orders of magnitude below ``phi`` to several periods.

    The rounding of ``phi + u`` moves the result by up to half an ulp of ``phi + u`` times the slope at ``phi + u``;
    next to a steep step of the integral of the first kind, that effect exceeds 1e-14.
    """
    # --- arrange ----------------------
    rng = random.Random(f"{phi_draw_name} {log2_u_low}")
    arguments = [
        (
            rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(log2_u_low, log2_u_high),
            _PHI_DRAWS[phi_draw_name](rng),
            10.0 ** rng.uniform(-24.0, math.log10(0.9)),
        )
        for _ in range(_N_RANDOM_ARGUMENTS)
    ]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for u, phi, m1 in arguments:
            m = 1 - mpmath.mpf(m1)
            angle = mpmath.mpf(phi) + mpmath.mpf(u)
            exact = mpmath_function(angle, m) - mpmath_function(mpmath.mpf(phi), m)
            delta = mpmath.sqrt(mpmath.cos(angle) ** 2 + m1 * mpmath.sin(angle) ** 2)
            if mpmath_function is mpmath.ellipf:
                slope = 1 / delta
            else:
                slope = delta
            error = abs(mpmath.mpf(function(u, phi, m1)) - exact)
            assert error <= 1e-14 * abs(exact) + slope * math.ulp(phi + u), (u, phi, m1)


@pytest.mark.parametrize("function, mpmath_function", _FUNCTIONS)
@pytest.mark.parametrize("u", [1e-3, 1.0, 3.0, -5.0, 1e6])
def test_difference_at_m1_1_is_the_offset(function, mpmath_function, u):
    """At ``m1 = 1``, that is ``m = 0``, both integrals are the angle itself."""
    assert function(u, 0.25, 1.0) == pytest.approx(u, rel=1e-14, abs=0.0)


@pytest.mark.parametrize("function, mpmath_function", _FUNCTIONS)
@pytest.mark.parametrize(
    "u, phi, m1, expected",
    [
        (0.0, 0.5, 0.25, 0.0),
        (1.0, 0.5, 0.0, math.nan),
        (1.0, 0.5, 1.5, math.nan),
        (math.inf, 0.5, 0.25, math.nan),
        (1.0, -math.inf, 0.25, math.nan),
        (math.nan, 0.5, 0.25, math.nan),
        (1.0, math.nan, 0.25, math.nan),
        (1.0, 0.5, math.nan, math.nan),
    ],
)
def test_difference_at_special_values(function, mpmath_function, u, phi, m1, expected):
    """Each difference is 0 at ``u = 0``, and NaN for ``m1`` outside ``(0, 1]`` and for an infinite or NaN argument."""
    assert function(u, phi, m1) == pytest.approx(expected, abs=0.0, nan_ok=True)
