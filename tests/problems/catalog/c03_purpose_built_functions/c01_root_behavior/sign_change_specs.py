"""This module holds the data for checking the sign of the sawtooth power function next to its roots."""

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec


def roots_to_check_of_sawtooth_power(problem, c):
    """Return the roots of up to 3 of the teeth. The root of the tooth with index ``k`` is ``(k + c)/(n + 1)``."""
    n, _ = problem.id.param_values
    # only a tooth with ``abs(k - c*n) < (n + 1)/2`` reaches 0, and these values of k all lie within that range
    return [
        RootToCheck(x=(k + c) / (n + 1.0), sign_right_of_root=1.0) for k in sorted({0, round(0.2 * n), -round(0.2 * n)})
    ]


def x_value_pairs_of_sawtooth_power(problem, root):
    """Return the pair at ``10^-6`` of a tooth's width from the root."""
    distance = 1e-6 / (problem.id.param_values[0] + 1.0)
    return ((root.x - distance, root.x + distance),)


SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(3, 1, 4, 2),
        c_values=(0.05,),
        roots_to_check=roots_to_check_of_sawtooth_power,
        x_value_pairs_around_root=x_value_pairs_of_sawtooth_power,
    ),
)
