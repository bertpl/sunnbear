"""This module declares the presentation of `LZ4`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import LZ4


class LZ4Presentation(SolverPresentation, solver=LZ4):
    """`LZ4Presentation` declares what a reader sees of `LZ4` and its config."""

    readable_name = "LZ4"
    citations = (
        SolverCitation("Le85b", {PublicationRole.INTRODUCES}),
        SolverCitation("Le84", {PublicationRole.DESCRIBES, PublicationRole.REPORTS_RESULTS}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="LZ4",
            core_short_name="LZ4",
            core_group=CoreSolverGroup.BOUNDED_CONVERGENCE,
            summary=(
                "Le's algorithm LZ4 (Le, 1985): a third-order step that uses the first and second derivatives of "
                "f, estimated from 3 function values, with a Newton step or bisection where that step is unsuitable."
            ),
        ),
    )
