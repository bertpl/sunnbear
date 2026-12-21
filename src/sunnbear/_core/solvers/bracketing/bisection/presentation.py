"""This module declares the presentation of `Bisection`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import Bisection


class BisectionPresentation(SolverPresentation, solver=Bisection):
    """`BisectionPresentation` declares what a reader sees of `Bisection` and its configs."""

    readable_name = "Bisection"
    citations = (
        SolverCitation("Atkinson89", {PublicationRole.DESCRIBES, PublicationRole.REPORTS_RESULTS}),
        SolverCitation("Press07", {PublicationRole.DESCRIBES}),
        SolverCitation("Chandrupatla97", {PublicationRole.REPORTS_RESULTS}),
        SolverCitation("Ganchovski26a", {PublicationRole.REPORTS_RESULTS}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="Bisection",
            summary=("Bisection, which splits the interval at its midpoint in every iteration."),
        ),
    )
