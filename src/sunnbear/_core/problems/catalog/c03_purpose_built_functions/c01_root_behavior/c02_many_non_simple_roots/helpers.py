"""This module holds the condition on ``n`` of the sines with ``n`` roots in the category "Many non-simple roots"."""


def is_valid_root_count(n: float) -> bool:
    """Return whether ``n`` is an odd whole number of at least 3, the root count that these formulas require."""
    return n == int(n) and n >= 3.0 and int(n) % 2 == 1
