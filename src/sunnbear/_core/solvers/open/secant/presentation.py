"""This module declares the presentation of `Secant`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import Secant


class SecantPresentation(SolverPresentation, solver=Secant):
    """`SecantPresentation` declares what a reader sees of `Secant` and its configs."""

    readable_name = "Secant"
    citations = (
        SolverCitation("Atkinson89", {PublicationRole.DESCRIBES}),
        SolverCitation("Press07", {PublicationRole.DESCRIBES}),
        SolverCitation("Oliveira21", {PublicationRole.REPORTS_RESULTS}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="Secant",
            summary=(
                "The secant method in the form of SciPy's newton without a derivative: an open method, whose "
                "iterates may leave the initial interval."
            ),
        ),
    )
