"""This module holds the limits on the parameters that the formulas of cn and dn share."""

# At this m1, the slope of cn at its roots and the lowest value of dn, both equal to sqrt(m1) in absolute value, are
# about 10^-105. For a much smaller m1, the square of a function value next to a root would no longer fit in float64,
# and some solvers square function values.
LOWEST_M1 = 2.0**-700
# At `LOWEST_M1`, the quarter period K is below 2^8. Up to this number of periods, x therefore stays well below 2^50,
# the highest |x| for which `jacobi_cn` and `jacobi_dn_difference` find the nearest multiple of K without an error.
HIGHEST_N_PERIODS = 2.0**36
