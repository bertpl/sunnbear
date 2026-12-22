"""This module declares the presentation of `Chandrupatla`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import Chandrupatla


class ChandrupatlaPresentation(SolverPresentation, solver=Chandrupatla):
    """`ChandrupatlaPresentation` declares what a reader sees of `Chandrupatla` and its configs."""

    readable_name = "Chandrupatla"
    citations = (SolverCitation("Chandrupatla97", {PublicationRole.INTRODUCES}),)
    config_presentations = (
        SolverConfigPresentation(
            readable_name="Chandrupatla",
            core_short_name="Chandrupatla",
            core_group=CoreSolverGroup.BRENT_AND_SIMPLIFICATIONS,
            summary=(
                "Chandrupatla's method (Chandrupatla, 1997), as the BASIC listing of its article: inverse "
                "quadratic interpolation where the article shows it to be well conditioned, and bisection "
                "everywhere else."
            ),
        ),
    )
