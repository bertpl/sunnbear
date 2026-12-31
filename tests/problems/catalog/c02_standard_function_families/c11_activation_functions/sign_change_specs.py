"""This module holds the data for checking the sign of the activation functions at the floats next to their root."""

import functools

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_floats_from_root

from .mpmath_comparison_specs import MPMATH_ACTIVATIONS


def roots_to_check(root_at_c_0_of, problem, c):
    """Return the root, at which the function has to be exactly 0 if that root is ``x = c``."""
    root_at_c_0 = root_at_c_0_of(*problem.id.param_values)
    # an exact root other than x = c is rarely a float, so the function is not 0 at the rounded root
    return (RootToCheck(x=root_at_c_0 + c, sign_right_of_root=None, requires_zero_value=root_at_c_0 == 0.0),)


SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        # The values leave out c = 0, where the floats next to a root x = c are subnormal.
        c_values=(0.05, -0.07),
        roots_to_check=functools.partial(roots_to_check, root_at_c_0_of),
        # The formulas of `MPMATH_ACTIVATIONS` are ``A(x - c - x0) - A(-x0)``, with ``A`` the activation function and
        # ``x0`` a parameter. Subtracting the 2 float64 values of ``A`` would make the function exactly 0 on an interval
        # around the root, so the spec checks the floats directly next to it.
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
    )
    for formula_number, root_at_c_0_of in (
        *((number, lambda *_: 0.0) for number in MPMATH_ACTIVATIONS),
        # This entry is `LeakyReLU`.
        ((2, 11, 7), lambda *_: 0.0),
        # This entry is `LogisticSigmoid`.
        ((2, 11, 8), lambda r, _d1, _d2: r),
        # This entry is `ReLU`.
        ((2, 11, 9), lambda d, _d1: d),
    )
)
