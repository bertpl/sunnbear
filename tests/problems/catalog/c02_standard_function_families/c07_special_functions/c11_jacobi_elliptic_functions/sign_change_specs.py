"""This module holds the data for checking the sign of the Jacobi elliptic functions cn and dn next to their roots."""

import functools
import math

import mpmath

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec

from .mpmath_comparison_specs import cn_root, dn_root


def roots_to_check(root_at_c_0_of, problem, c):
    """Return the first 2 roots, the middle and the last one.

    The function is negative right of a root with an even index, and positive right of one with an odd index.
    """
    n = int(problem.id.param_values[1])
    with mpmath.workdps(40):
        return [
            RootToCheck(
                x=float(root_at_c_0_of(problem.id.param_values, i_root) + c),
                sign_right_of_root=2.0 * (i_root % 2) - 1.0,
            )
            for i_root in sorted({0, min(1, 2 * n), n, 2 * n})
        ]


def x_value_pairs(root_at_c_0_of, problem, root):
    """Return the pair at 4 ulps from the root, and the pair halfway to the closest other root."""
    with mpmath.workdps(40):
        # the distances between neighboring roots take only 2 values, which alternate
        roots_at_c_0 = [root_at_c_0_of(problem.id.param_values, i_root) for i_root in range(3)]
        distance_to_closest_root = min(roots_at_c_0[1] - roots_at_c_0[0], roots_at_c_0[2] - roots_at_c_0[1])
        half_distance_to_closest_root = float(0.5 * distance_to_closest_root)
    return [
        (root.x - distance, root.x + distance) for distance in (4.0 * math.ulp(root.x), half_distance_to_closest_root)
    ]


SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 0.1),
        roots_to_check=functools.partial(roots_to_check, root_at_c_0_of),
        x_value_pairs_around_root=functools.partial(x_value_pairs, root_at_c_0_of),
    )
    for formula_number, root_at_c_0_of in (((2, 7, 11, 2), cn_root), ((2, 7, 11, 3), dn_root))
)
