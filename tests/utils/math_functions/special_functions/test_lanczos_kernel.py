"""`dd_lanczos_kernel` agrees with mpmath, also next to its zeros and the end of the kernel."""

import random

import mpmath
import pytest

from sunnbear._core.utils.double_double import DoubleDouble, two_sum
from sunnbear._core.utils.math_functions import dd_lanczos_kernel
from tests.utils.double_double.helpers import to_mpmath

# mpmath computes the reference values with this many decimal digits.
_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 60


@pytest.mark.parametrize("n", [1.0, 2.0, 5.0, 64.0, 2.0**20])
def test_dd_lanczos_kernel_agrees_with_mpmath(n):
    """The kernel is within a relative error of ``1e-30/(1 - |x|/n)`` of ``sinc(x)*sinc(x/n)``, at random ``x`` and next
    to the integers, which are its zeros and its end."""
    # --- arrange ----------------------
    rng = random.Random(n)
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        x = rng.uniform(-n, n)
        arguments.append(two_sum(x, rng.uniform(-1.0, 1.0) * 2.0**-54 * x))
        integer = float(rng.randint(0, min(int(n), 100)))
        arguments.append(two_sum(integer, -(2.0 ** -rng.randint(2, 45))))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            y = to_mpmath(x)
            exact = mpmath.sincpi(y) * mpmath.sincpi(y / n)
            error = abs(to_mpmath(dd_lanczos_kernel(x, n)) - exact)
            assert error <= 1e-30 / (1 - abs(y) / n) * abs(exact), x


@pytest.mark.parametrize("x, expected", [(0.0, 1.0), (1.0, 0.0), (3.0, 0.0), (-3.0, 0.0), (3.5, 0.0), (2.0**60, 0.0)])
def test_dd_lanczos_kernel_at_the_crest_the_zeros_and_beyond_its_end(x, expected):
    """The kernel of size 3 is 1 at 0, 0 at the other integers, and 0 from its end on."""
    assert dd_lanczos_kernel(DoubleDouble(x, 0.0), 3.0) == DoubleDouble(expected, 0.0)
