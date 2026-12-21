"""This module declares the presentation of `LZ3`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import LZ3


class LZ3Presentation(SolverPresentation, solver=LZ3):
    """`LZ3Presentation` declares what a reader sees of `LZ3` and its config."""

    readable_name = "LZ3"
    citations = (SolverCitation("Le85a", {PublicationRole.INTRODUCES}),)
    config_presentations = (
        SolverConfigPresentation(
            readable_name="LZ3",
            summary=(
                "Le's algorithm LZ3 (Le, 1985): the middle of the roots of 2 straight lines, 1 through the interval "
                "bounds and 1 through the newest bound and the bound that it replaced, and bisection after 2 "
                "iterations in a row that leave the interval wider than 0.6 times its previous width, or near an "
                "inflection point."
            ),
        ),
    )
