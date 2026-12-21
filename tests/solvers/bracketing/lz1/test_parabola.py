"""These tests assert that `LZ1` computes the parabola through 3 x-values and its root in the interval, also where the
parabola is nearly straight, and takes the interval's midpoint where rounding leaves no root there."""

import mpmath
import pytest

from sunnbear.solvers import LZ1


@pytest.mark.parametrize(
    "x1, f1, x2, f2, x3, f3",
    [
        pytest.param(0.0, -1.0, 1.0, 2.0, 3.0, 5.0, id="root_nearer_to_x1"),
        pytest.param(0.0, -5.0, 1.0, 2.0, 3.0, 3.0, id="root_nearer_to_x2"),
        pytest.param(3.0, 1.0, 2.0, -0.5, 0.5, -4.0, id="x_values_in_descending_order"),
        pytest.param(10.0, 30.0, 0.0, -40.0, -1.0, -36.0, id="other_root_nearer_to_x2"),
        pytest.param(0.0, -1.0, 1.0, 2.0, 2.0, 5.0, id="straight_line"),
        pytest.param(0.0, -1.0, 1.0, 2.0, 2.0, 5.0 + 1e-13, id="nearly_straight_line"),
        pytest.param(0.0, -1.0, 1.0, 2.0, 1.0 + 1e-8, 3.0, id="steep_between_x2_and_x3"),
        pytest.param(0.0, -1e-3, 1.0, 1e6, 2.0, 5e6, id="f1_much_smaller_than_f2"),
        pytest.param(0.0, -1e6, 1.0, 1e-3, 2.0, 5e6, id="f2_much_smaller_than_f1"),
        pytest.param(0.0, -1e250, 1.0, 2e250, 3.0, 5e250, id="products_of_f_overflow"),
        pytest.param(0.0, -1e-250, 1.0, 2e-250, 3.0, 5e-250, id="products_of_f_underflow"),
    ],
)
def test_the_root_matches_a_high_precision_reference(x1: float, f1: float, x2: float, f2: float, x3: float, f3: float):
    """The root matches the one that mpmath computes for the same parabola with 60 digits."""
    # --- act --------------------------
    root = LZ1._parabola_root(x1, x2, *LZ1._parabola_coefficients(x1, f1, x2, f2, x3, f3))

    # --- assert -----------------------
    assert root == pytest.approx(_high_precision_parabola_root(x1, f1, x2, f2, x3, f3), rel=0.0, abs=1e-14)


@pytest.mark.parametrize(
    "x3",
    [
        pytest.param(0.2, id="negative_discriminant"),
        pytest.param(0.3, id="root_outside_the_interval"),
    ],
)
def test_the_midpoint_replaces_a_root_that_rounding_moves_out_of_the_interval(x3: float):
    """On ``-x^2``, whose double root lies at ``x1 = 0``, rounding leaves no root in the interval, so the method returns
    the interval's midpoint, 0.05; ``f1`` is a tiny positive number, so that ``f`` has opposite signs at the bounds."""
    # --- arrange ----------------------
    coefficients = LZ1._parabola_coefficients(0.0, 1e-20, 0.1, -(0.1**2), x3, -(x3**2))

    # --- act / assert -----------------
    assert LZ1._parabola_root(0.0, 0.1, *coefficients) == 0.05


def test_the_parabola_passes_through_the_3_x_values():
    """On the points ``(3, 1)``, ``(1, 2)`` and ``(0, -4)``, the parabola takes each function value at its x-value.

    The parabola is a function of ``t``, which is 1 at ``x1``, 0 at ``x2`` and ``(x3 - x2) / (x1 - x2)`` at ``x3``.
    """
    # --- act --------------------------
    a, b, c = LZ1._parabola_coefficients(3.0, 1.0, 1.0, 2.0, 0.0, -4.0)

    # --- assert -----------------------
    values = [(a * t + b) * t + c for t in (1.0, 0.0, -0.5)]
    assert values == pytest.approx([1.0, 2.0, -4.0], rel=1e-15)


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _high_precision_parabola_root(x1: float, f1: float, x2: float, f2: float, x3: float, f3: float) -> float:
    """Return the root between ``x1`` and ``x2`` of the parabola through 3 x-values, computed with 60 digits."""
    with mpmath.workdps(60):
        x1, f1, x2, f2, x3, f3 = (mpmath.mpf(value) for value in (x1, f1, x2, f2, x3, f3))
        slope_12 = (f1 - f2) / (x1 - x2)
        a = (slope_12 - (f2 - f3) / (x2 - x3)) / (x1 - x3)
        b = slope_12 + a * (x2 - x1)
        if a == 0:
            offsets = [-f2 / b]
        else:
            square_root = mpmath.sqrt(b * b - 4 * a * f2)
            offsets = [(-b + square_root) / (2 * a), (-b - square_root) / (2 * a)]
        (root,) = [float(x2 + offset) for offset in offsets if min(x1, x2) <= x2 + offset <= max(x1, x2)]
        return root
