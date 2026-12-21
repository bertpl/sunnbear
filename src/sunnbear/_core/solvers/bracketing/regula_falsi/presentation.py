"""This module declares the presentation of `RegulaFalsi`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import RegulaFalsi


class RegulaFalsiPresentation(SolverPresentation, solver=RegulaFalsi):
    """`RegulaFalsiPresentation` declares what a reader sees of `RegulaFalsi` and its configs."""

    readable_name = "Regula Falsi"
    citations = (
        SolverCitation("Ford97", {PublicationRole.DESCRIBES}),
        SolverCitation("Press07", {PublicationRole.DESCRIBES}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="Regula Falsi",
            summary=(
                "The classic regula falsi method, which evaluates the zero of the secant through the 2 interval "
                "bounds in every iteration, without any modification against its stall on a convex or concave "
                "function."
            ),
        ),
    )
