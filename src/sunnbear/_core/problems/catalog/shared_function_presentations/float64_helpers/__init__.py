"""This package declares what a reader sees of the shared functions of the IEEE 754 64-bit float helpers."""

from .tiny_linear_term import TINY_LINEAR_TERM_PRESENTATION

# The presentations, in the order in which a reader sees them within the group.
PRESENTATIONS = (TINY_LINEAR_TERM_PRESENTATION,)
