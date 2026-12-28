import mpmath
import pytest

from sunnbear._core.utils.math_functions import logit, softplus_difference


@pytest.mark.parametrize("p", [5e-324, 2.0**-1000, 1e-20, 0.01, 0.25, 0.499, 0.5, 0.501, 0.99, 1.0 - 2.0**-53])
def test_logit_agrees_with_mpmath(p):
    """`logit` is within 1e-15 of mpmath's ``log(p/(1 - p))``, or within a relative 1e-15 where it is larger than 1."""
    # --- arrange ----------------------
    with mpmath.workdps(50):
        expected = float(mpmath.log(mpmath.mpf(p) / (1 - mpmath.mpf(p))))

    # --- act / assert -----------------
    assert logit(p) == pytest.approx(expected, rel=1e-15, abs=1e-15)


@pytest.mark.parametrize(
    "y, dy",
    [
        # these cases lie on both sides of dy = 700, and where expm1(dy) overflows
        *[
            (y, dy)
            for y in [-1000.0, -720.0, -100.0, -0.3, 0.0, 0.3, 100.0, 1e6]
            for dy in [699.9, 700.1, 710.0, 1e6, 1e12]
        ],
        # these cases lie on both sides of y = -700, and where logistic(y) underflows
        *[(y, dy) for y in [-699.9, -700.1, -745.5, -1000.0] for dy in [0.9, 1.1, 300.0, 699.0]],
    ],
)
def test_softplus_difference_keeps_its_relative_accuracy_for_arguments_of_large_magnitude(y, dy):
    """`softplus_difference` agrees with mpmath within a relative 1e-13, or within 1e-300 if that is larger."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        logistic_y = 1 / (1 + mpmath.exp(-mpmath.mpf(y)))
        expected = float(mpmath.log1p(logistic_y * mpmath.expm1(mpmath.mpf(dy))))

    # --- act / assert -----------------
    assert softplus_difference(y, dy) == pytest.approx(expected, rel=1e-13, abs=1e-300)
