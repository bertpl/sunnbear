"""This module holds the data for comparing the activation functions with mpmath."""

import functools

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_from_bounds_to_root


def mpmath_elu(y, alpha):
    """Return ``ELU(y)``: ``y`` for ``y > 0``, and ``alpha*expm1(y)`` otherwise."""
    if y > 0:
        return y
    else:
        return alpha * mpmath.expm1(y)


# MPMATH_ACTIVATIONS maps the number of each formula of the form ``A(x - c - x0) - A(-x0)`` to its activation function
# ``A`` in mpmath; only the activation function of ELU uses its ``alpha`` argument.
MPMATH_ACTIVATIONS = {
    (2, 11, 1): lambda y, alpha: y * mpmath.ncdf(y),
    (2, 11, 2): lambda y, alpha: y / (1 + mpmath.exp(-y)),
    (2, 11, 3): lambda y, alpha: mpmath.log(1 + mpmath.exp(y)),
    (2, 11, 4): mpmath_elu,
    (2, 11, 5): lambda y, alpha: y * mpmath.tanh(mpmath.log(1 + mpmath.exp(y))),
    (2, 11, 6): lambda y, alpha: y / (1 + abs(y)),
}


def activation_minus_its_value_at_the_root_in_mpmath(activation, x, c, *param_values):
    """Return ``A(x - c - x0) - A(-x0)``.

    At ``x0 = 100``, computing softplus, ELU or Mish adds a term of about 10^-43 to 1 or -1. Next to the root, the 2
    values of ``A`` that are subtracted differ by only about 10^-55. The computation therefore uses 100 digits, which
    leaves about 45 correct digits in that difference.
    """
    *alpha_values, x0, _, _ = param_values
    alpha = alpha_values[0] if alpha_values else None
    with mpmath.workdps(100):
        return activation(mpmath.mpf(x) - c - mpmath.mpf(x0), alpha) - activation(-mpmath.mpf(x0), alpha)


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=functools.partial(activation_minus_its_value_at_the_root_in_mpmath, activation),
        c_values=(0.0,),
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda _problem, c: c,
            x_values_close_to_root=lambda _problem, root: (root - 1e-9, root + 1e-12),
        ),
        rel_tolerance=1e-12,
        abs_tolerance=1e-300,
    )
    for formula_number, activation in MPMATH_ACTIVATIONS.items()
)
