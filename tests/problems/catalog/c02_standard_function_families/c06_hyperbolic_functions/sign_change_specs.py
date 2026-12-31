"""This module holds the data for checking the sign of the hyperbolic function formulas at the floats next to their
root.

The hyperbolic function's values at such a float and at the root can round to the same float64, so subtracting them
could give 0 where the formula has to be positive or negative.
"""

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_floats_from_root


def roots_to_check_of_hyperbolic_cosine(problem, _c):
    """Return the root ``b/2``."""
    return (RootToCheck(x=0.5 * problem.id.param_values[0], sign_right_of_root=1.0, requires_zero_value=True),)


def roots_to_check_of_falling_function(problem, _c):
    """Return the root ``r``."""
    return (RootToCheck(x=problem.id.param_values[0], sign_right_of_root=-1.0, requires_zero_value=True),)


SIGN_CHANGE_SPECS = (
    *(
        SignChangeSpec(
            formula_number=formula_number,
            c_values=(0.0,),
            roots_to_check=roots_to_check,
            x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
        )
        for formula_number, roots_to_check in (
            ((2, 6, 2), roots_to_check_of_hyperbolic_cosine),
            ((2, 6, 4), roots_to_check_of_falling_function),
            ((2, 6, 5), roots_to_check_of_falling_function),
            ((2, 6, 6), roots_to_check_of_falling_function),
        )
    ),
    # the hyperbolic tangent formula at d = 1, where it is tanh(x - c), and 1 + tanh(x - c) rounds to 1 next to the root
    SignChangeSpec(
        formula_number=(2, 6, 3),
        c_values=(0.0, 0.3, -0.7),
        roots_to_check=lambda _problem, c: (RootToCheck(x=c, sign_right_of_root=1.0, requires_zero_value=True),),
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
        is_checked=lambda problem: problem.id.param_values[1] == 1.0,
    ),
)
