"""The product and the reciprocal of complex double-doubles agree with mpmath to double-double accuracy."""

import mpmath
import pytest

from sunnbear._core.utils.double_double import ComplexDoubleDouble, DoubleDouble, cdd_mul, cdd_reciprocal

from .helpers import MPMATH_DIGITS, to_mpmath

_Z = ComplexDoubleDouble(DoubleDouble(1.5, 1e-17), DoubleDouble(-0.7, 3e-18))
_W = ComplexDoubleDouble(DoubleDouble(-2.25, 1e-16), DoubleDouble(0.1, -5e-19))


def _complex_to_mpmath(z: ComplexDoubleDouble) -> mpmath.mpc:
    """Return `z` as a complex number of mpmath."""
    return mpmath.mpc(to_mpmath(z.re), to_mpmath(z.im))


@pytest.mark.parametrize(
    "value, expected_fun", [(cdd_mul(_Z, _W), lambda z, w: z * w), (cdd_reciprocal(_Z), lambda z, w: 1 / z)]
)
def test_complex_arithmetic_agrees_with_mpmath(value, expected_fun):
    """The result is within 1e-30 of mpmath's, relatively."""
    with mpmath.workdps(MPMATH_DIGITS):
        expected = expected_fun(_complex_to_mpmath(_Z), _complex_to_mpmath(_W))
        assert abs(_complex_to_mpmath(value) - expected) <= 1e-30 * abs(expected)
