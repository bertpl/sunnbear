"""`SharedFunctionGroup` names the groups of the shared functions, as a reader sees them listed."""

from enum import StrEnum


# ==================================================================================================
#  SharedFunctionGroup
# ==================================================================================================
class SharedFunctionGroup(StrEnum):
    """`SharedFunctionGroup` holds the groups of the shared functions.

    Each member's value is the group's name for a reader. The order of the members is the order in which a reader sees
    the groups, from generic to specific.
    """

    SIGN_DEPENDENT_POWERS_AND_SLOPES = "Sign-dependent powers and slopes"
    FLOAT64_HELPERS = "IEEE 754 64-bit float helpers"
    NOISE = "Noise"
    OSCILLATION = "Oscillation"
    PROBABILITY_DISTRIBUTIONS = "Probability distributions"
