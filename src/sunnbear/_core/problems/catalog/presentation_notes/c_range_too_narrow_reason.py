"""This module holds the reason of a parameter condition whose limit is set by the range of ``c``."""


def c_range_too_narrow_reason() -> str:
    """Return the clause that gives the reason for a limit beyond which no test problem has a usable range of ``c``.

    A condition gives its limit first, and then this clause, as in "The root lies at least $2^{-20}$ from the pole,
    because ...". Beyond such a limit, a tiny change of ``c`` already changes the number of roots in the interval, so
    candidate validation finds no range of ``c`` that is wide enough.
    """
    return r"because beyond this limit, the range of $\c$ is too narrow for a valid test problem"
