import operator
import random
from fractions import Fraction

import mpmath
import pytest

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div,
    dd_div_float,
    dd_mul,
    dd_mul_float,
    dd_sub,
    dd_sub_float,
)

from .helpers import MPMATH_DIGITS, error_in_106_bit_ulps, random_double_double, to_mpmath

_N_RANDOM_PAIRS = 1000
# The exponents of the operands' hi parts span a range wide enough for sums of very different magnitudes, and narrow
# enough that no product or quotient leaves the range where the arithmetic keeps all its digits.
_SMALLEST_EXPONENT = -200
_LARGEST_EXPONENT = 200


def _random_pairs(seed: int) -> list[tuple[DoubleDouble, DoubleDouble]]:
    """Return `_N_RANDOM_PAIRS` pairs of random double-doubles."""
    rng = random.Random(seed)
    return [
        (
            random_double_double(rng, smallest_exponent=_SMALLEST_EXPONENT, largest_exponent=_LARGEST_EXPONENT),
            random_double_double(rng, smallest_exponent=_SMALLEST_EXPONENT, largest_exponent=_LARGEST_EXPONENT),
        )
        for _ in range(_N_RANDOM_PAIRS)
    ]


def _cancelling_pairs(seed: int) -> list[tuple[DoubleDouble, DoubleDouble]]:
    """Return pairs ``(a, b)`` whose sum ``a + b`` is a random fraction 2^-1 to 2^-150 of ``a``.

    Where the fraction is 2^-53 or smaller, the sum cancels all of ``a.hi``, and the smaller the fraction, the more of
    ``a.lo`` it cancels too.
    """
    rng = random.Random(seed)
    pairs = []
    for _ in range(_N_RANDOM_PAIRS):
        a = random_double_double(rng, smallest_exponent=-10, largest_exponent=10)
        a_exact = Fraction(a.hi) + Fraction(a.lo)
        rest = a_exact * Fraction(rng.uniform(-1.0, 1.0)) * Fraction(2) ** -rng.randint(1, 150)
        pairs.append((a, DoubleDouble.from_fraction(rest - a_exact)))
    return pairs


@pytest.mark.parametrize(
    "function, mpmath_operation, largest_106_bit_ulps",
    [
        (dd_add, operator.add, 2.0),
        (dd_sub, operator.sub, 2.0),
        (dd_mul, operator.mul, 4.0),
        (dd_div, operator.truediv, 8.0),
    ],
)
def test_operation_agrees_with_mpmath(function, mpmath_operation, largest_106_bit_ulps):
    """Each operation on 2 double-doubles is within its bound of mpmath's result, in ulps of a 106-bit significand."""
    for a, b in _random_pairs(seed=1):
        # --- arrange ------------------
        with mpmath.workdps(MPMATH_DIGITS):
            exact = mpmath_operation(to_mpmath(a), to_mpmath(b))

        # --- act ----------------------
        result = function(a, b)

        # --- assert -------------------
        assert error_in_106_bit_ulps(result, exact) <= largest_106_bit_ulps


@pytest.mark.parametrize(
    "function, mpmath_operation, largest_106_bit_ulps",
    [
        (dd_add_float, operator.add, 2.0),
        (dd_sub_float, operator.sub, 2.0),
        (dd_mul_float, operator.mul, 3.0),
        (dd_div_float, operator.truediv, 4.0),
    ],
)
def test_float_operation_agrees_with_mpmath(function, mpmath_operation, largest_106_bit_ulps):
    """Each operation on a double-double and a float64 is within its bound of mpmath's result."""
    for a, b in _random_pairs(seed=2):
        # --- arrange ------------------
        with mpmath.workdps(MPMATH_DIGITS):
            exact = mpmath_operation(to_mpmath(a), mpmath.mpf(b.hi))

        # --- act ----------------------
        result = function(a, b.hi)

        # --- assert -------------------
        assert error_in_106_bit_ulps(result, exact) <= largest_106_bit_ulps


@pytest.mark.parametrize(
    "function, mpmath_operation, sign_of_second_operand",
    [(dd_add, operator.add, 1.0), (dd_sub, operator.sub, -1.0)],
)
def test_sum_keeps_its_relative_accuracy_where_it_cancels(function, mpmath_operation, sign_of_second_operand):
    """`dd_add` and `dd_sub` stay within 2 ulps where the operands cancel in all their digits but a few."""
    for a, b in _cancelling_pairs(seed=3):
        # --- arrange ------------------
        second_operand = DoubleDouble(sign_of_second_operand * b.hi, sign_of_second_operand * b.lo)
        with mpmath.workdps(MPMATH_DIGITS):
            exact = mpmath_operation(to_mpmath(a), to_mpmath(second_operand))

        # --- act ----------------------
        result = function(a, second_operand)

        # --- assert -------------------
        assert error_in_106_bit_ulps(result, exact) <= 2.0


@pytest.mark.parametrize(
    "float_form, full_form",
    [
        (dd_add_float, dd_add),
        (dd_sub_float, dd_sub),
        (dd_mul_float, dd_mul),
        (dd_div_float, dd_div),
    ],
)
def test_float_form_equals_full_form_with_lo_of_0(float_form, full_form):
    """Each `_float` form returns exactly what its full form returns for a second operand with a ``lo`` of 0."""
    for a, b in _random_pairs(seed=4):
        # --- act ----------------------
        result = float_form(a, b.hi)

        # --- assert -------------------
        assert result == full_form(a, DoubleDouble(b.hi, 0.0))


@pytest.mark.parametrize(
    "function, divisor",
    [(dd_div, DoubleDouble(0.0, 0.0)), (dd_div_float, 0.0)],
)
def test_division_by_0_raises(function, divisor):
    """A quotient by 0 raises `ZeroDivisionError`, in plain Python and in numba."""
    # --- act / assert -----------------
    with pytest.raises(ZeroDivisionError):
        function(DoubleDouble(1.0, 0.0), divisor)
