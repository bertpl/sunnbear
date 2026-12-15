import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import bessel_jv, bessel_jv_difference, bessel_jv_of_sum
from sunnbear._core.utils.math_functions.special_functions.bessel_real_order import _miller_backward_recurrence

_MPMATH_DIGITS = 60
# A difference with |u| down to 2^-50 cancels about 15 digits of the 2 values of J_nu, so the differences need more
# digits.
_MPMATH_DIGITS_FOR_DIFFERENCES = 100
_N_RANDOM_ARGUMENTS = 150
# `bessel_jv` calls functions of the platform's math library, such as `math.pow` and `math.sin`, whose errors differ
# between platforms; the bound leaves 2 ulps of margin above the 6 ulps that `bessel_jv` documents.
_BESSEL_JV_ULPS = 8.0
_LARGEST_ORDER = 20.0


def _hankel_min_x(nu: float) -> float:
    """Return the x from which `bessel_jv` uses Hankel's expansion, as its module docstring states."""
    return max(28.0, 0.5 * nu * nu)


# Each entry draws random pairs of an order and an argument from 1 regime of `bessel_jv`; the module docstring of
# `bessel_real_order` describes the regimes.
_REGIME_DRAWS = {
    "the power series": lambda rng, nu: rng.uniform(1e-6, 1.0) * math.sqrt(nu + 1.0),
    "Miller's recurrence": lambda rng, nu: rng.uniform(math.sqrt(nu + 1.0), _hankel_min_x(nu)),
    "Hankel's expansion": lambda rng, nu: _hankel_min_x(nu) * 2.0 ** rng.uniform(0.0, 20.0),
}


@pytest.mark.parametrize("regime", list(_REGIME_DRAWS))
def test_bessel_jv_agrees_with_mpmath(regime):
    """`bessel_jv` is within `_BESSEL_JV_ULPS` of mpmath's value in each regime, for orders from 0 to 20."""
    # --- arrange ----------------------
    rng = random.Random(regime)
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        nu = rng.choice([float(rng.randint(0, 20)), rng.uniform(0.0, _LARGEST_ORDER)])
        arguments.append((nu, _REGIME_DRAWS[regime](rng, nu)))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for nu, x in arguments:
            exact = mpmath.besselj(nu, x)
            assert abs(mpmath.mpf(bessel_jv(nu, x)) - exact) <= _BESSEL_JV_ULPS * math.ulp(float(exact)), (nu, x)


# The zeros lie in each of the 3 regimes: the first zeros of a large order and the zeros of a small order below 28 in
# Miller's recurrence, and the higher zeros of a small order, and those of J_20 above 200, in Hankel's expansion.
_ORDERS_AND_ZERO_INDICES = [
    (0.0, 1),
    (0.0, 3),
    (0.0, 12),
    (0.25, 2),
    (0.5, 30),
    (1.0, 9),
    (2.5, 1),
    (7.2, 4),
    (12.75, 1),
    (20.0, 1),
    (20.0, 5),
    (20.0, 55),
]


@pytest.mark.parametrize("nu, m", _ORDERS_AND_ZERO_INDICES)
def test_bessel_jv_keeps_its_relative_accuracy_next_to_its_zeros(nu, m):
    """`bessel_jv` is within `_BESSEL_JV_ULPS` of mpmath's value at a relative distance from 2^-40 to 2^-10 of a zero,
    and has mpmath's sign at the floats directly next to the zero.

    At those floats, the error of the phase of Hankel's expansion, about ``exp(-2*x)`` with ``x`` its smallest argument
    28, is no longer small against the value, so only the sign is compared there.
    """
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        zero = float(mpmath.besseljzero(nu, m))
    near_arguments = [zero * (1.0 + sign * 2.0**-k) for k in range(10, 41, 3) for sign in (-1.0, 1.0)]
    adjacent_arguments = [zero + i * math.ulp(zero) for i in range(-3, 4)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in near_arguments:
            exact = mpmath.besselj(nu, x)
            assert abs(mpmath.mpf(bessel_jv(nu, x)) - exact) <= _BESSEL_JV_ULPS * math.ulp(float(exact)), x
        for x in adjacent_arguments:
            assert (bessel_jv(nu, x) > 0.0) == (mpmath.besselj(nu, x) > 0), x


@pytest.mark.parametrize("n", [0.0, 1.0, 2.0, 5.0])
def test_bessel_jv_at_a_negative_argument_follows_the_parity_of_an_integer_order(n):
    """At an integer order ``n``, ``J_n(-x) = (-1)^n*J_n(x)``."""
    for x in (0.5, 3.0, 40.0):
        assert bessel_jv(n, -x) == (-1.0) ** int(n) * bessel_jv(n, x)


@pytest.mark.parametrize(
    "nu, x, expected",
    [
        (0.0, 0.0, 1.0),
        (2.5, 0.0, 0.0),
        (3.0, math.inf, 0.0),
        (2.5, -1.0, math.nan),
        (-1.0, 1.0, math.nan),
        (20.5, 1.0, math.nan),
        (math.nan, 1.0, math.nan),
        (1.0, math.nan, math.nan),
    ],
)
def test_bessel_jv_at_special_values(nu, x, expected):
    """`bessel_jv` is 1 at 0 for the order 0, 0 at 0 for a positive order and 0 at infinity, and NaN for a negative
    argument at a non-integer order, outside the orders from 0 to 20 and for NaN."""
    assert bessel_jv(nu, x) == pytest.approx(expected, abs=0.0, nan_ok=True)


@pytest.mark.parametrize("nu", [0.0, 0.25, 1.0, 2.5, 7.25, 12.75, 20.0])
def test_bessel_jv_difference_keeps_its_relative_accuracy(nu):
    """`bessel_jv_difference` is within 1e-13 of mpmath's ``J_nu(r + u) - J_nu(r)``, relatively, plus the effect of
    rounding ``r + u`` to float64 where ``|u|`` is large, for ``r`` within 3/4 of a zero and ``|u|`` from 2^-50 to 1.

    Within 3/4 of a zero, ``J_nu'(r)`` is not close to 0, so the difference keeps its relative accuracy. Where ``|u|``
    exceeds ``r/4`` or 2, the function evaluates ``J_nu`` at the float64 nearest to ``r + u``, which moves the result
    by up to ``J_nu'(r + u)`` times half an ulp of ``r + u``, and the 2 values of ``J_nu`` each carry their own error.
    """
    # --- arrange ----------------------
    rng = random.Random(nu)
    with mpmath.workdps(_MPMATH_DIGITS):
        zeros = [float(mpmath.besseljzero(nu, m)) for m in (1, 2, 5, 12)]
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        r = rng.choice(zeros) + rng.uniform(-0.75, 0.75)
        u = rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-50.0, 0.0)
        arguments.append((u, r))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        for u, r in arguments:
            x = mpmath.mpf(r) + mpmath.mpf(u)
            exact = mpmath.besselj(nu, x) - mpmath.besselj(nu, r)
            if abs(u) > min(0.25 * r, 2.0):
                rounding_effect = abs(mpmath.besselj(nu, x, 1)) * math.ulp(r + u) + 2.0 * _BESSEL_JV_ULPS * 2.0**-53
            else:
                rounding_effect = 0.0
            error = abs(mpmath.mpf(bessel_jv_difference(nu, u, r)) - exact)
            assert error <= 1e-13 * abs(exact) + rounding_effect, (u, r)


def test_bessel_jv_difference_keeps_its_relative_accuracy_in_the_flat_start():
    """`bessel_jv_difference` is within 1e-13 of mpmath's ``J_nu(r + u) - J_nu(r)``, relatively, also where ``r`` lies
    in the range of the power series, ``r^2 <= nu + 1``, in the flat start of a large order."""
    # --- arrange ----------------------
    nu = 12.75
    rng = random.Random(nu)
    arguments = [
        (rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-50.0, -3.0), rng.uniform(0.5, math.sqrt(nu + 1.0)))
        for _ in range(_N_RANDOM_ARGUMENTS)
    ]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        for u, r in arguments:
            exact = mpmath.besselj(nu, mpmath.mpf(r) + mpmath.mpf(u)) - mpmath.besselj(nu, r)
            error = abs(mpmath.mpf(bessel_jv_difference(nu, u, r)) - exact)
            assert error <= 1e-13 * abs(exact), (u, r)


@pytest.mark.parametrize("nu, m", _ORDERS_AND_ZERO_INDICES)
def test_bessel_jv_of_sum_keeps_its_sign_and_relative_accuracy_next_to_a_zero(nu, m):
    """With ``r`` the float64 nearest to a zero, `bessel_jv_of_sum` is within 1e-12 of mpmath's ``J_nu(r + u)``,
    relatively, plus 1e-25, with mpmath's sign, from ``|u|`` of 1 down to offsets that put ``r + u`` closer to the
    zero than the spacing of the floats there.

    Next to the zero, the value is ``J_nu(r)`` plus a Taylor series in ``u``, and the 2 nearly cancel where ``r + u``
    lies closer to the zero than ``r``; their sum keeps the absolute error of ``J_nu(r)``, below 1e-25, as
    `bessel_jv` documents.
    """
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        zero = mpmath.besseljzero(nu, m)
        r = float(zero)
        offset_to_zero = float(zero - r)
    offsets = [sign * 2.0**-k for k in range(0, 61, 4) for sign in (-1.0, 1.0)]
    offsets += [offset_to_zero * (1.0 + sign * 2.0**-k) for k in (2, 10, 30) for sign in (-1.0, 1.0)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        for u in offsets:
            exact = mpmath.besselj(nu, mpmath.mpf(r) + mpmath.mpf(u))
            value = bessel_jv_of_sum(nu, u, r)
            assert (value > 0.0) == (exact > 0), u
            assert abs(mpmath.mpf(value) - exact) <= 1e-12 * abs(exact) + 1e-25, u


@pytest.mark.parametrize("function", [bessel_jv_difference, bessel_jv_of_sum])
@pytest.mark.parametrize(
    "nu, u, r",
    [
        (1.0, 0.5, 0.0),
        (1.0, 0.5, -1.0),
        (1.0, 0.5, math.inf),
        (1.0, 0.5, math.nan),
        (1.0, math.nan, 5.0),
        (math.nan, 0.5, 5.0),
        (20.5, 0.5, 5.0),
    ],
)
def test_bessel_jv_difference_and_of_sum_are_nan_outside_their_domain(function, nu, u, r):
    """`bessel_jv_difference` and `bessel_jv_of_sum` are NaN where ``r`` is not a positive finite float, outside the
    orders from 0 to 20 and for NaN."""
    assert math.isnan(function(nu, u, r))


@pytest.mark.parametrize("u", [0.0, 3.0])
def test_bessel_jv_difference_and_of_sum_match_bessel_jv(u):
    """`bessel_jv_difference` is 0 at ``u = 0``, and `bessel_jv_of_sum` is `bessel_jv` at ``r + u`` where
    ``|u|`` exceeds the range of the Taylor series."""
    # --- arrange ----------------------
    nu = 2.5
    r = 7.0

    # --- act --------------------------
    difference = bessel_jv_difference(nu, u, r)
    value = bessel_jv_of_sum(nu, u, r)

    # --- assert -----------------------
    assert difference == bessel_jv(nu, r + u) - bessel_jv(nu, r)
    if u != 0.0:
        assert value == bessel_jv(nu, r + u)


def test_miller_backward_recurrence_scales_its_values_before_they_overflow():
    """From a start order far above ``x``, where the values of Miller's recurrence would overflow float64, the scaled
    values stay finite and keep the ratios ``J_k(x)/J_0(x)`` of mpmath."""
    # --- arrange ----------------------
    v = 0.0
    x = 1.0
    n_start = 300

    # --- act --------------------------
    f_hi, f_lo = _miller_backward_recurrence(v, x, n_start)

    # --- assert -----------------------
    assert all(math.isfinite(value) for value in f_hi)
    with mpmath.workdps(_MPMATH_DIGITS):
        for k in (1, 2, 5):
            ratio = (mpmath.mpf(f_hi[k]) + mpmath.mpf(f_lo[k])) / (mpmath.mpf(f_hi[0]) + mpmath.mpf(f_lo[0]))
            exact = mpmath.besselj(k, x) / mpmath.besselj(0, x)
            assert abs(ratio - exact) <= 1e-25 * abs(exact), k
