"""This module declares the presentation of `LZ1`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import LZ1


class LZ1Presentation(SolverPresentation, solver=LZ1):
    """`LZ1Presentation` declares what a reader sees of `LZ1` and its config."""

    readable_name = "LZ1"
    citations = (
        SolverCitation("Le85a", {PublicationRole.INTRODUCES}),
        SolverCitation("Le84", {PublicationRole.DESCRIBES, PublicationRole.REPORTS_RESULTS}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="LZ1",
            summary=(
                "Le's algorithm LZ1 (Le, 1985): quadratic interpolation with a step past the interpolated x-value, "
                "bisection after an iteration that leaves the interval wider than 2/3 of its previous width, and a "
                "step to the interpolated x-value itself once the interpolating parabola has predicted the function "
                "well twice in a row."
            ),
        ),
    )
