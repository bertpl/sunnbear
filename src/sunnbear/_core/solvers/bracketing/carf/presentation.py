"""This module declares the presentation of `CARF`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

from .solver import CARF


class CARFPresentation(SolverPresentation, solver=CARF):
    """`CARFPresentation` declares what a reader sees of `CARF` and its configs."""

    readable_name = "CARF"
    citations = (
        SolverCitation("Gao26", {PublicationRole.INTRODUCES}),
        SolverCitation("Brent71", {PublicationRole.DESCRIBES}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="CARF",
            summary=(
                "The Curvature-Adaptive Root Finder of Gao (2026), reconstructed from the article and its results."
            ),
        ),
    )
