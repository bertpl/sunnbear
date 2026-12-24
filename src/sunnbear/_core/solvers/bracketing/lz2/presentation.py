"""This module declares the presentation of `LZ2`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import LZ2


class LZ2Presentation(SolverPresentation, solver=LZ2):
    """`LZ2Presentation` declares what a reader sees of `LZ2` and its config."""

    readable_name = "LZ2"
    citations = (
        SolverCitation("Le85a", {PublicationRole.INTRODUCES}),
        SolverCitation("Le84", {PublicationRole.DESCRIBES, PublicationRole.REPORTS_RESULTS}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="LZ2",
            summary=(
                "Le's algorithm LZ2 (Le, 1985): quadratic interpolation, with a step past the interpolated x-value "
                "after 1 iteration that leaves the interval wider than 0.6 times its previous width, and bisection "
                "after 2 such iterations in a row."
            ),
        ),
    )
