"""`CoreSolverGroup` groups the core solver configs by the idea behind their method."""

from enum import Enum


# ==================================================================================================
#  CoreSolverGroup
# ==================================================================================================
class CoreSolverGroup(Enum):
    """`CoreSolverGroup` groups the core solver configs by the idea behind their method, for a consumer that shows them.

    The core configs are the configs whose role is used to characterize the test problems. Each one names its group in
    its `SolverConfigPresentation`, as in ``core_group=CoreSolverGroup.BRENT``.

    A config's group follows from what the article of its method presents as the method's main idea, never from how
    many evaluations the config takes.

    The members stand in the order in which a reader sees the groups: the group of the most widely used method first,
    then the other groups by the year of their earliest method, and `OTHER` last.

    Attributes:
        readable_name: The group's name for a reader, as plain text.
        description: One sentence, as plain text, that tells a reader what the group's methods have in common.
    """

    BRENT = (
        "Brent & simplifications",
        "Brent's method, which combines inverse quadratic interpolation with bisection, and simpler methods that "
        "combine the same 2 steps.",
    )
    MODIFIED_REGULA_FALSI = (
        "Modified regula falsi",
        "Regula falsi methods that scale down the function value at an interval bound that stays in place, so that "
        "both bounds move toward the root.",
    )
    BOUNDED_CONVERGENCE = (
        "Bounded convergence",
        "Methods designed to converge fast while they guarantee a limit on the number of function evaluations, "
        "relative to the number that bisection needs.",
    )
    OTHER = (
        "Other",
        "Methods whose main idea fits none of the other groups.",
    )

    def __init__(self, readable_name: str, description: str) -> None:
        """Set the member's attributes from its value."""
        self.readable_name = readable_name
        self.description = description
