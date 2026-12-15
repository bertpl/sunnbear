import random
from fractions import Fraction

import numba
import pytest

from sunnbear._core.utils.double_double import fast_two_sum, two_product, two_sum

from .helpers import random_float

_N_RANDOM_PAIRS = 2000
_SMALLEST_SUBNORMAL = 5e-324
_SMALLEST_NORMAL = 2.2250738585072014e-308
_LARGEST_FLOAT = 1.7976931348623157e308

# Each pair has |a| >= |b|, so that `fast_two_sum` applies too. The pairs cover:
# - exponents far apart;
# - sums that cancel fully or in part;
# - ties of the rounding;
# - operands and sums in the subnormal range or next to it.
_ADVERSARIAL_SUM_PAIRS = [
    (1e300, 1e-300),
    (1.0, 2.0**-53),
    (1.0, -(2.0**-54)),
    (1.0 + 2.0**-52, 2.0**-53),
    (1.0, -0.9999999999999999),
    (3.0, -1e-17),
    (2.0**1023, 2.0**970),
    (_LARGEST_FLOAT, -_LARGEST_FLOAT),
    (_LARGEST_FLOAT, -1.0),
    (2.0 * _SMALLEST_SUBNORMAL, _SMALLEST_SUBNORMAL),
    (_SMALLEST_NORMAL, -_SMALLEST_SUBNORMAL),
    (_SMALLEST_NORMAL, -(_SMALLEST_NORMAL - _SMALLEST_SUBNORMAL)),
    (-0.0, 0.0),
    (0.1, 0.2),
]

# The pairs reach both paths of `two_product` that scale a factor down, from a large factor and from a large product,
# and products whose rounding error is the smallest that is still exact: the product of the ulps of the factors is
# 2^-1074.
_ADVERSARIAL_PRODUCT_PAIRS = [
    (1.3 * 2.0**1000, 1.7),
    (1.7, -1.3 * 2.0**1000),
    (1.37 * 2.0**510, 1.41 * 2.0**511),
    (1.41 * 2.0**511, -1.37 * 2.0**510),
    (_LARGEST_FLOAT, 0.75),
    (1.5 * 2.0**1000, 1.1 * 2.0**-1000),
    ((1.0 + 2.0**-52) * 2.0**-500, (1.0 + 2.0**-51) * 2.0**-470),
    (3.0 * _SMALLEST_SUBNORMAL, 1.5 * 2.0**900),
    (1.0 + 2.0**-52, 1.0 - 2.0**-53),
    (0.1, 0.1),
    (1.0 / 3.0, 3.0),
    (0.0, 5.0),
    (-0.0, 1.0),
]


def _random_pairs(*, smallest_exponent: int, largest_exponent: int) -> list[tuple[float, float]]:
    """Return `_N_RANDOM_PAIRS` pairs of random floats with exponents in the given range."""
    rng = random.Random(1)
    return [
        (
            random_float(rng, smallest_exponent=smallest_exponent, largest_exponent=largest_exponent),
            random_float(rng, smallest_exponent=smallest_exponent, largest_exponent=largest_exponent),
        )
        for _ in range(_N_RANDOM_PAIRS)
    ]


@pytest.mark.parametrize("a, b", _ADVERSARIAL_SUM_PAIRS)
@pytest.mark.parametrize("transformation", [two_sum, fast_two_sum])
def test_sum_is_exact_on_adversarial_pairs(transformation, a, b):
    """`two_sum` and `fast_two_sum` return the rounded sum and its exact rounding error."""
    # --- act --------------------------
    result = transformation(a, b)

    # --- assert -----------------------
    assert result.hi == a + b
    assert Fraction(result.hi) + Fraction(result.lo) == Fraction(a) + Fraction(b)


def test_two_sum_is_exact_on_random_pairs():
    """`two_sum` is exact for random pairs with exponents far apart and close together, in either order."""
    for a, b in _random_pairs(smallest_exponent=-1000, largest_exponent=1000) + _random_pairs(
        smallest_exponent=-3, largest_exponent=3
    ):
        # --- act ----------------------
        result = two_sum(a, b)

        # --- assert -------------------
        assert Fraction(result.hi) + Fraction(result.lo) == Fraction(a) + Fraction(b)


def test_fast_two_sum_is_exact_on_random_pairs():
    """`fast_two_sum` is exact for random pairs passed with the larger operand first."""
    for a, b in _random_pairs(smallest_exponent=-1000, largest_exponent=1000) + _random_pairs(
        smallest_exponent=-3, largest_exponent=3
    ):
        # --- arrange ------------------
        larger, smaller = sorted([a, b], key=abs, reverse=True)

        # --- act ----------------------
        result = fast_two_sum(larger, smaller)

        # --- assert -------------------
        assert Fraction(result.hi) + Fraction(result.lo) == Fraction(a) + Fraction(b)


@pytest.mark.parametrize("a, b", _ADVERSARIAL_PRODUCT_PAIRS)
def test_two_product_is_exact_on_adversarial_pairs(a, b):
    """`two_product` returns the rounded product and its exact rounding error, also for factors that it scales."""
    # --- act --------------------------
    result = two_product(a, b)

    # --- assert -----------------------
    assert result.hi == a * b
    assert Fraction(result.hi) + Fraction(result.lo) == Fraction(a) * Fraction(b)


def test_two_product_is_exact_on_random_pairs():
    """`two_product` is exact for random pairs whose product's rounding error is above the subnormal range."""
    for a, b in _random_pairs(smallest_exponent=-480, largest_exponent=500):
        # --- act ----------------------
        result = two_product(a, b)

        # --- assert -------------------
        assert Fraction(result.hi) + Fraction(result.lo) == Fraction(a) * Fraction(b)


@pytest.mark.parametrize(
    "transformation, a, b",
    [
        (two_sum, 1.0, 2.0**-60),
        (fast_two_sum, 1.0, 2.0**-60),
        (two_product, 1.0 + 2.0**-30, 1.0 + 2.0**-30),
    ],
)
def test_transformation_keeps_its_rounding_error_in_a_fastmath_caller(transformation, a, b):
    """A caller's `fastmath` does not reach the transformations, which would turn their rounding error into 0.

    A transformation compiled with ``inline="always"`` fails this test. numba inlines only a function that the caller
    refers to by name, so the caller is defined here, not passed the transformation as an argument.
    """

    # --- arrange ----------------------
    @numba.njit(fastmath=True)
    def call_with_fastmath(a, b):
        return transformation(a, b)

    # --- act / assert -----------------
    assert call_with_fastmath(a, b).lo == 2.0**-60
