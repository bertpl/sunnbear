"""`CoreSolverGroup` groups the core solver configs by the idea behind their method."""

from enum import Enum


# ==================================================================================================
#  CoreSolverGroup
# ==================================================================================================
class CoreSolverGroup(Enum):
    """`CoreSolverGroup` groups the core solver configs by the idea behind their method, for a consumer that shows them.

    The core configs are the configs whose role is used to characterize the test problems.

    A config's group follows from what the article of its method presents as the method's main idea, never from how
    many evaluations the config takes.

    The members stand in the groups' display order:

    - the group of the most widely used method first;
    - then the other groups, by the year of their earliest method;
    - `OTHER` last.

    Attributes:
        readable_name: The group's name for a reader, as plain text.
        description: 1 or 2 sentences, as plain text, that tell a reader what the group's methods have in common.
    """

    BRENT_AND_SIMPLIFICATIONS = (
        "Brent & simplifications",
        "Brent's method combines inverse quadratic interpolation with bisection and secant steps in an intricate way. "
        "The other methods aim at simplifying and improving upon it.",
    )
    MODIFIED_REGULA_FALSI = (
        "Modified regula falsi",
        "This family of methods aims to improve convergence behavior of regula falsi by using an adjusted function "
        "value at the static end of the interval.",
    )
    BOUNDED_CONVERGENCE = (
        "Bounded convergence",
        "These methods are explicitly designed to converge within a guaranteed number of function evaluations, usually "
        "connected to the number of bisection iterations.",
    )
    OTHER = (
        "Other",
        "The main idea of each of these methods fits none of the other groups.",
    )

    def __init__(self, readable_name: str, description: str) -> None:
        """Set the member's attributes from its value."""
        self.readable_name = readable_name
        self.description = description
