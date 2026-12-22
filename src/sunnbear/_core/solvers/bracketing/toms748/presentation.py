"""This module declares the presentation of `TOMS748`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import TOMS748


class TOMS748Presentation(SolverPresentation, solver=TOMS748):
    """`TOMS748Presentation` declares what a reader sees of `TOMS748` and its configs."""

    readable_name = "TOMS 748"
    citations = (SolverCitation("Alefeld95", {PublicationRole.INTRODUCES}),)
    config_presentations = (
        SolverConfigPresentation(
            solver_kwargs={"k": 1},
            readable_name="TOMS 748 (k=1)",
            core_short_name="TOMS 748",
            core_group=CoreSolverGroup.OTHER,
            summary=(
                "Algorithm 4.1 of Alefeld, Potra and Shi (1995), the case $k = 1$ of its Algorithm 5.7, as the "
                "article states it."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"k": 2},
            readable_name="TOMS 748 (k=2)",
            summary=(
                "Algorithm 4.2 of Alefeld, Potra and Shi (1995), the case $k = 2$ of its Algorithm 5.7, as the "
                "article states it."
            ),
        ),
    )
