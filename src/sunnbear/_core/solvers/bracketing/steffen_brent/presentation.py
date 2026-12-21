"""This module declares the presentation of `SteffenBrent`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import SteffenBrent


class SteffenBrentPresentation(SolverPresentation, solver=SteffenBrent):
    """`SteffenBrentPresentation` declares what a reader sees of `SteffenBrent` and its configs."""

    readable_name = "Steffen-Brent"
    citations = (
        SolverCitation("Steffen25", {PublicationRole.INTRODUCES}),
        SolverCitation("Brent71", {PublicationRole.DESCRIBES}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="Steffen-Brent",
            summary=("The modified Brent method of Steffen et al. (2025), as the article's Algorithm 2."),
        ),
    )
