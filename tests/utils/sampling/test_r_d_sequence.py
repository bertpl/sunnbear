"""`compute_r_d_points` gives the points of Roberts' R_d sequence, built on the generalized golden ratio phi_d, which
`compute_generalized_golden_ratio` computes to the nearest float64."""

import math

import numpy as np
import pytest

from sunnbear._core.utils.sampling import compute_generalized_golden_ratio, compute_r_d_points


# ==================================================================================================
#  R_d points
# ==================================================================================================
def test_compute_r_d_points_steps_by_the_inverse_powers_of_phi_d():
    """In 2 dimensions, point k, counted from 1, lies at `frac(0.5 + k*alpha_j)` along axis `j`, with
    `alpha_0 = 1/phi_2` and `alpha_1 = alpha_0/phi_2`."""
    # --- arrange ----------------------
    phi = compute_generalized_golden_ratio(n_dims=2)
    alpha_0 = 1.0 / phi
    alpha_1 = alpha_0 / phi
    ks = np.arange(1, 6, dtype=np.float64)

    # --- act --------------------------
    points = compute_r_d_points(n_points=5, n_dims=2)

    # --- assert -----------------------
    expected = np.column_stack([(0.5 + ks * alpha_0) % 1.0, (0.5 + ks * alpha_1) % 1.0])
    np.testing.assert_array_equal(points, expected)


# ==================================================================================================
#  Generalized golden ratio
# ==================================================================================================
@pytest.mark.parametrize(
    "n_dims, phi",
    [
        # phi_1 is the golden ratio
        (1, (1 + math.sqrt(5)) / 2),
        # phi_2 is the plastic number, the real root of x^3 = x + 1, 1.3247179572447460...
        (2, 1.324717957244746),
    ],
)
def test_compute_generalized_golden_ratio_of_known_constants(n_dims, phi):
    """phi_1 and phi_2 are the float64 values of the golden ratio and the plastic number."""
    assert compute_generalized_golden_ratio(n_dims=n_dims) == phi


# for 5 and 7 dimensions, bisection ends with the root nearer its lower bound; for the others, nearer its upper bound
@pytest.mark.parametrize("n_dims", [1, 2, 3, 4, 5, 7, 8])
def test_compute_generalized_golden_ratio_is_the_nearest_float_to_the_root(n_dims):
    """phi_d solves x^(d+1) = x + 1 more closely than either neighboring float64 value."""
    # --- act --------------------------
    phi = compute_generalized_golden_ratio(n_dims=n_dims)

    # --- assert -----------------------
    def residual(x: float) -> float:
        return abs(x ** (n_dims + 1) - x - 1)

    assert residual(phi) <= residual(math.nextafter(phi, 1.0))
    assert residual(phi) <= residual(math.nextafter(phi, 2.0))
