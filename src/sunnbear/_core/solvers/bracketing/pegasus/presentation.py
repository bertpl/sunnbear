"""This module declares the presentation of `Pegasus`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import Pegasus


class PegasusPresentation(SolverPresentation, solver=Pegasus):
    """`PegasusPresentation` declares what a reader sees of `Pegasus` and its configs."""

    readable_name = "Pegasus"
    citations = (
        SolverCitation("Dowell72", {PublicationRole.INTRODUCES}),
        SolverCitation("Ford97", {PublicationRole.DESCRIBES, PublicationRole.REPORTS_RESULTS}),
        SolverCitation("Anderson73", {PublicationRole.REPORTS_RESULTS}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="Pegasus",
            summary=(
                "The Pegasus method of Dowell and Jarratt (1972): regula falsi that multiplies the function value "
                r"of an interval bound that it keeps twice in a row by $f_{\text{previous}} / (f_{\text{previous}} "
                r"+ f_{\text{new}})$."
            ),
        ),
    )
