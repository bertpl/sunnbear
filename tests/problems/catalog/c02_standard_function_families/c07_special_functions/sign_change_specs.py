"""This module holds the data for checking the sign of the functions whose roots lie at the multiples of a half
period."""

import mpmath

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec


def roots_to_check_at_multiples_of(half_period_of, problem, c):
    """Return the first 2 roots, the middle and the last one."""
    first_param, n, _, _ = problem.id.param_values
    with mpmath.workdps(40):
        half_period = half_period_of(first_param)
        # f is positive right of an even multiple of the half period, and negative right of an odd one
        return [
            RootToCheck(x=float(i_root * half_period + c), sign_right_of_root=1.0 - 2.0 * (i_root % 2.0))
            for i_root in sorted({0.0, min(1.0, 2.0 * n), n, 2.0 * n})
        ]


def spec_of_function_with_roots_at_multiples_of_half_period(formula_number, half_period_of, *, smallest_distance):
    """Return the spec that checks the sign at `smallest_distance`, 0.5 and 1.5 from each root.

    The half period has to be greater than each of these distances, so that no other root lies between a root and the
    x-values around it.
    """
    return SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 0.1),
        roots_to_check=lambda problem, c: roots_to_check_at_multiples_of(half_period_of, problem, c),
        x_value_pairs_around_root=lambda _problem, root: [
            (root.x - distance, root.x + distance) for distance in (smallest_distance, 0.5, 1.5)
        ],
    )


SIGN_CHANGE_SPECS = (
    # This spec covers Jacobi's theta function 1.
    spec_of_function_with_roots_at_multiples_of_half_period(
        (2, 7, 10, 1), lambda _q1: mpmath.pi, smallest_distance=1e-6
    ),
    # This spec covers the Jacobi elliptic function sn. Its last roots lie so far from 0 that a distance of
    # 1e-6 is too small compared with the spacing of the floats there.
    spec_of_function_with_roots_at_multiples_of_half_period(
        (2, 7, 11, 1), lambda m1: mpmath.pi / mpmath.agm(1, mpmath.sqrt(m1)), smallest_distance=1e-4
    ),
    # This spec covers the Clausen function.
    spec_of_function_with_roots_at_multiples_of_half_period(
        (2, 7, 13, 3), lambda _s: mpmath.pi, smallest_distance=1e-6
    ),
)
