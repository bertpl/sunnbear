"""The interval of the Bessel function of the 2nd kind holds ``2*n - 1`` zeros of ``Y_nu``."""

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 6, 2)


@pytest.mark.parametrize("nu", [0.0, 0.5, 7.5, 20.0])
@pytest.mark.parametrize("n", [1, 2, 8])
def test_interval_holds_2n_minus_1_zeros(nu, n):
    """The upper bound lies halfway between zero number ``2*n - 1`` and zero number ``2*n`` of ``Y_nu``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act --------------------------
    _, b = formula.interval_bounds(nu, float(n), 0.25)

    # --- assert -----------------------
    expected = (mpmath.besselyzero(nu, 2 * n - 1) + mpmath.besselyzero(nu, 2 * n)) / 2
    assert b == pytest.approx(float(expected), rel=1e-14)
