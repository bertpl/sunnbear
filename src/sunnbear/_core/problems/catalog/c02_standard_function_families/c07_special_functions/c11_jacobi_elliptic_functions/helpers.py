"""This module holds what the formulas of sn, cn and dn share: limits, a closed-form value, and the definition of F."""

import math

# At this m1, the slope of cn at its roots and the lowest value of dn, both equal to sqrt(m1) in absolute value, are
# about 10^-105. For a much smaller m1, the square of a function value next to a root would no longer fit in float64,
# and some solvers square function values.
LOWEST_M1 = 2.0**-700
# At `LOWEST_M1`, the quarter period K is below 2^8. Up to this number of periods, x therefore stays well below 2^50,
# the highest |x| for which `jacobi_cn` and `jacobi_dn_difference` find the nearest multiple of K without an error.
HIGHEST_N_PERIODS = 2.0**36
# This is K(1/2), the quarter period of sn and cn, and half the period of dn, for m1 = 1/2. The formulas' test cases use
# it.
QUARTER_PERIOD_AT_ONE_HALF = math.gamma(0.25) ** 2 / (4.0 * math.sqrt(math.pi))

# This is the definition of F, the incomplete elliptic integral of the 1st kind, and the note that explains it.
INCOMPLETE_INTEGRAL_DEFINITION = (r"\fn{F}(\x)", r"\int_0^{\x} \frac{1}{\sqrt{\cos^2(t) + \param{m1} \sin^2(t)}} \, dt")
INCOMPLETE_INTEGRAL_NOTE = (
    r"$\fn{F}$ is the incomplete elliptic integral of the 1st kind with the parameter $m = 1 - \param{m1}$, and "
    r"$\fn{F}^{-1}$ is its inverse function."
)
