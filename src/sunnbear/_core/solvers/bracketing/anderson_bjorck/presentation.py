"""This module declares the presentation of `AndersonBjorck`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import AndersonBjorck


class AndersonBjorckPresentation(SolverPresentation, solver=AndersonBjorck):
    """`AndersonBjorckPresentation` declares what a reader sees of `AndersonBjorck` and its configs."""

    readable_name = "Anderson-Björck"
    citations = (
        SolverCitation("Anderson73", {PublicationRole.INTRODUCES}),
        SolverCitation("Ford97", {PublicationRole.DESCRIBES, PublicationRole.REPORTS_RESULTS}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="Anderson-Björck",
            core_short_name="Anderson-Björck",
            core_group=CoreSolverGroup.MODIFIED_REGULA_FALSI,
            summary=(
                "The method of Anderson and Björck (1973): regula falsi that multiplies the function value of an "
                r"interval bound that it keeps twice in a row by $1 - f_{\text{new}} / f_{\text{previous}}$, or by "
                "0.5 where that is not positive."
            ),
        ),
    )
