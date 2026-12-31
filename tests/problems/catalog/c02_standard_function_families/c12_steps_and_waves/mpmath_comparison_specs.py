"""This module holds the data for comparing the triangle wave with mpmath, at ``c = 0``."""

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_at_fractions_from_a_to_b


def triangle_wave_in_mpmath(x, _c, d, _b):
    """Return ``(2/pi)*asin(cos(pi*x)) - d``, the formula at ``c = 0``.

    Its 1st term is another form of the triangle wave.
    """
    with mpmath.workdps(50):
        return 2 / mpmath.pi * mpmath.asin(mpmath.cos(mpmath.pi * mpmath.mpf(x))) - mpmath.mpf(d)


MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 12, 5),
        mpmath_function=triangle_wave_in_mpmath,
        c_values=(0.0,),
        x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 0.03, 0.41, 0.77, 1.0),
        abs_tolerance=1e-15,
        takes_every_test_problem=True,
    ),
)
