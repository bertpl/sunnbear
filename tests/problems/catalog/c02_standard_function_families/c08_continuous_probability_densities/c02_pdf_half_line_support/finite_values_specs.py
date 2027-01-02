"""This module holds the data for checking that the densities with half-line support are finite at the end of their
support and past it."""

from tests.problems.helpers.finite_values import FiniteValuesSpec

from .mpmath_comparison_specs import DISTRIBUTIONS


def x_and_c_values_around_support_end(problem):
    """Yield the support's end, an x-value left of it, and x-values far right of the interval, for a ``c`` that shifts x
    and a ``c`` that stretches it."""
    for c in (-0.5, 0.0, 0.5):
        # the support's end lies at x = c for c <= 0, and stays at x = 0 for c > 0
        x_end = min(c, 0.0)
        for x in (x_end, x_end - 1.0, 1e3 * problem.b, 1e300):
            yield x, c


FINITE_VALUES_SPECS = tuple(
    FiniteValuesSpec(formula_number=formula_number, x_and_c_values=x_and_c_values_around_support_end)
    for formula_number in DISTRIBUTIONS
)
