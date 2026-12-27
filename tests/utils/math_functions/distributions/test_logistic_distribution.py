import mpmath
import pytest

from sunnbear._core.utils.math_functions import logit


@pytest.mark.parametrize("p", [5e-324, 2.0**-1000, 1e-20, 0.01, 0.25, 0.499, 0.5, 0.501, 0.99, 1.0 - 2.0**-53])
def test_logit_agrees_with_mpmath(p):
    """`logit` is within 1e-15 of mpmath's ``log(p/(1 - p))``, or within a relative 1e-15 where it is larger than 1."""
    # --- arrange ----------------------
    with mpmath.workdps(50):
        expected = float(mpmath.log(mpmath.mpf(p) / (1 - mpmath.mpf(p))))

    # --- act / assert -----------------
    assert logit(p) == pytest.approx(expected, rel=1e-15, abs=1e-15)
