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
                "Le's algorithm LZ3 (Le, 1985): a step to the middle between the roots of 2 straight lines, one "
                "through the function values at the interval bounds and the other through those at the newest bound "
                "and at the bound that it replaced; bisection after 2 iterations in a row that leave the interval "
                "wider than 0.6 times its previous width, or near an inflection point."
            ),
        ),
    )
