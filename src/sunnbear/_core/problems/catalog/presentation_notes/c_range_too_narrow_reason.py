"""This module holds the reason of a parameter condition whose limit is set by the range of ``c``."""


def c_range_too_narrow_reason() -> str:
    """Return the reason for a limit beyond which few or no test problems have a usable range of ``c``, as a clause.

    A condition gives its limit first, and then this clause, as in "The root lies at least $2^{-20}$ from the pole,
    because ...".

    Beyond such a limit, a tiny change of ``c`` already changes the number of roots in the interval, so candidate
    validation finds no range of ``c`` that is wide enough. The clause says "soon", because some test problems just
    beyond the limit can still be valid.
    """
    return r"because beyond this limit, the range of $\c$ soon gets too narrow for a valid test problem"
