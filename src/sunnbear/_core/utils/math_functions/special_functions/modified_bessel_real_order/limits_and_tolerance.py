"""This module holds the constants of this package: the largest order and argument, and the tolerance."""

# The documented accuracy is verified up to `LARGEST_ORDER`.
LARGEST_ORDER = 100.0
# Above `LARGEST_EVALUATED_X`, ``I_nu(x)`` overflows float64 and ``K_nu(x)`` is below half the smallest subnormal
# float64, for every order up to ``LARGEST_ORDER + 1``.
LARGEST_EVALUATED_X = 760.0
# The series and continued fractions in double-double arithmetic stop once a step changes the value by a relative amount
# below `RELATIVE_TOLERANCE`, which is far below the relative rounding error of a float64.
RELATIVE_TOLERANCE = 1e-22
