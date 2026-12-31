"""This module holds the data for comparing the sinc function and the Lanczos kernel with mpmath."""

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_from_bounds_to_root


# ==================================================================================================
#  Normalized sinc function
# ==================================================================================================
def mpmath_sinc(x):
    """Return the normalized sinc function, with its limit 1 at 0."""
    if x == 0:
        return mpmath.mpf(1)
    else:
        return mpmath.sinpi(x) / (mpmath.pi * x)


def sinc_function_in_mpmath(x, c, n, d):
    """Return ``sinc(x - c) - sinc(r)``, with the root ``r = n + d`` rounded to a float64."""
    with mpmath.workdps(60):
        return mpmath_sinc(mpmath.mpf(x) - c) - mpmath_sinc(mpmath.mpf(n + d))


# ==================================================================================================
#  Lanczos kernel
# ==================================================================================================
def mpmath_lanczos_kernel(x, n):
    """Return ``sinc(x)*sinc(x/n)``, and 0 from ``|x| = n`` on."""
    if abs(x) < n:
        return mpmath.sincpi(x) * mpmath.sincpi(x / n)
    else:
        return mpmath.mpf(0)


def root_of_lanczos_kernel_at_c_0(n, r):
    """Return the root at ``c = 0``: ``r``, or ``n + r`` for an ``r`` that is measured from ``n``."""
    if r > 0.0:
        return r
    else:
        return n + r


def lanczos_kernel_in_mpmath(x, c, n, r, _d):
    """Return ``L(x - c) - L(r0)``, with ``r0`` the root at ``c = 0``."""
    r0 = root_of_lanczos_kernel_at_c_0(n, r)
    with mpmath.workdps(60):
        return mpmath_lanczos_kernel(mpmath.mpf(x) - mpmath.mpf(c), n) - mpmath_lanczos_kernel(mpmath.mpf(r0), n)


def x_values_of_lanczos_kernel(problem, c):
    """Return x-values from the bounds to close to the root, and the end ``n + c`` of the kernel."""
    n, r, _ = problem.id.param_values
    r0 = root_of_lanczos_kernel_at_c_0(n, r)
    root = r0 + c
    return problem.a, 0.5 * r0 + c, root - 1e-9 * r0, root + 1e-9 * r0, 0.5 * (r0 + n) + c, n + c, problem.b


# ==================================================================================================
#  Specs
# ==================================================================================================
MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 7, 1, 1),
        mpmath_function=sinc_function_in_mpmath,
        c_values=(0.0,),
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda problem, _c: sum(problem.id.param_values),
            x_values_close_to_root=lambda problem, root: (
                root - 1e-6 * (problem.b - problem.a),
                root + 1e-6 * (problem.b - problem.a),
            ),
        ),
        rel_tolerance=1e-13,
    ),
    MpmathComparisonSpec(
        formula_number=(2, 7, 1, 4),
        mpmath_function=lanczos_kernel_in_mpmath,
        c_values=(0.0, 2.0**-30, -0.1),
        x_values_at_each_c=x_values_of_lanczos_kernel,
        rel_tolerance=1e-13,
        # the error of the double-doubles is 1e-30
        abs_tolerance=1e-30,
    ),
)
