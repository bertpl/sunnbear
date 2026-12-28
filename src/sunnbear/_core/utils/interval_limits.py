"""This module holds the limit on how far the interval of a test problem may lie from 0."""

# In a test problem of the benchmark suites, the larger ``|bound|`` of the interval is at most this many times the
# interval's width. Candidate validation applies the limit to every test problem, and its bound-to-width ratio check
# gives the reason. A formula applies the limit itself where a range of its parameters would exceed it.
MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO = 100.0
