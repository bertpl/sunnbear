"""This module holds the lowest valid distances of a root and of an interval bound from a zeta function's pole at 1."""

# At this distance of the root from the pole, a bound between them still leaves a wide enough range of ``c``.
LOWEST_DISTANCE_OF_ROOT_FROM_POLE = 2.0**-20
# For a bound closer to the pole than this, the range of ``c`` is too narrow for a valid test problem.
LOWEST_DISTANCE_OF_BOUND_FROM_POLE = 2.0**-30
