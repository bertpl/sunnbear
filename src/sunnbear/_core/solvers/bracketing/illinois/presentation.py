"""This module declares the presentation of `Illinois`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import Illinois


class IllinoisPresentation(SolverPresentation, solver=Illinois):
    """`IllinoisPresentation` declares what a reader sees of `Illinois` and its configs."""

    readable_name = "Illinois"
    citations = (
        SolverCitation("Dowell71", {PublicationRole.INTRODUCES}),
        SolverCitation("Ford97", {PublicationRole.DESCRIBES, PublicationRole.REPORTS_RESULTS}),
        SolverCitation("Oliveira21", {PublicationRole.REPORTS_RESULTS}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="Illinois",
            core_short_name="Illinois",
            core_group=CoreSolverGroup.MODIFIED_REGULA_FALSI,
            summary=(
                "The Illinois method of Dowell and Jarratt (1971): regula falsi that halves the function value of "
                "an interval bound that it keeps twice in a row."
            ),
        ),
    )
