"""This module holds the largest order and argument that the Bessel functions of this package take."""

# A larger order would make Miller's recurrence run longer.
LARGEST_ORDER = 20.0
# The documented accuracy is verified up to `LARGEST_X`. As x grows, the phase of Hankel's expansion loses accuracy,
# and from about 1e154 on, r^2 overflows in the Taylor series of J_nu about r, whose sum would then never end.
LARGEST_X = 1e12
