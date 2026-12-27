"""`dd_polygamma` agrees with mpmath for each of its orders, also next to the poles."""

import random

import mpmath
import pytest

from sunnbear._core.utils.double_double import DoubleDouble, two_sum
from sunnbear._core.utils.math_functions import HIGHEST_POLYGAMMA_ORDER, dd_polygamma
from tests.utils.double_double.helpers import to_mpmath

# mpmath computes the reference values with this many decimal digits, because an argument at 2^-120 from a pole at -64
# needs 38 digits for the pole and that distance alone.
_MPMATH_DIGITS = 80
_N_RANDOM_ARGUMENTS = 25


def _mpmath_polygamma_and_largest_term(n: int, x: mpmath.mpf) -> tuple[mpmath.mpf, mpmath.mpf]:
    """Return ``psi^(n)(x)``, and the largest absolute value among the terms of its recurrence.

    The recurrence (DLMF 5.15.5) moves ``x`` to at least 1, where ``(-1)^(n + 1)*n!*zeta(n + 1, x)`` is the function
    (DLMF 25.11.12). mpmath's own ``psi`` takes long for a high order next to a pole.
    """
    terms = []
    while x < 1:
        terms.append(1 / x ** (n + 1))
        x += 1
    terms.append(mpmath.zeta(n + 1, x))
    factor = (-1) ** (n + 1) * mpmath.factorial(n)
    return factor * mpmath.fsum(terms), mpmath.factorial(n) * max(abs(term) for term in terms)


def _random_arguments(rng: random.Random) -> list[DoubleDouble]:
    """Return random arguments between the poles, right of them, far out on the tail, and next to a pole."""
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        for x in (rng.uniform(-65.0, 0.0), rng.uniform(0.0, 30.0), rng.uniform(1.0, 2.0) * 2.0 ** rng.randint(5, 40)):
            arguments.append(two_sum(x, 2.0**-55 * rng.uniform(-1.0, 1.0) * x))
        pole = -float(rng.randint(0, 64))
        arguments.append(two_sum(pole, rng.choice([-1.0, 1.0]) * rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(3, 120)))
    return arguments


@pytest.mark.parametrize("n", range(1, HIGHEST_POLYGAMMA_ORDER + 1))
def test_dd_polygamma_agrees_with_mpmath(n):
    """The function is within 1e-25 of mpmath, relative to the largest term of its sum."""
    # --- arrange / act / assert -------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in _random_arguments(random.Random(n)):
            exact, largest_term = _mpmath_polygamma_and_largest_term(n, mpmath.mpf(x.hi) + mpmath.mpf(x.lo))
            assert abs(to_mpmath(dd_polygamma(n, x)) - exact) <= 1e-25 * largest_term, x


@pytest.mark.parametrize("n", range(1, HIGHEST_POLYGAMMA_ORDER + 1))
def test_dd_polygamma_is_finite_at_a_distance_of_2_pow_minus_120_from_a_pole(n):
    """At a distance of ``delta = 2^-120`` from the pole at 0, the function is ``(-1)^(n + 1)*n!/delta^(n + 1)`` to
    float64 precision."""
    # --- arrange ----------------------
    expected = (-1.0) ** (n + 1) * float(mpmath.factorial(n)) * 2.0 ** (120 * (n + 1))

    # --- act / assert -----------------
    assert dd_polygamma(n, DoubleDouble(2.0**-120, 0.0)).hi == expected
