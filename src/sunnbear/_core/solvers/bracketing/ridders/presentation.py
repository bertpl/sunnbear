"""This module declares the presentation of `Ridders`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import Ridders
from .variant import RiddersVariant


class RiddersPresentation(SolverPresentation, solver=Ridders):
    """`RiddersPresentation` declares what a reader sees of `Ridders` and its configs."""

    readable_name = "Ridders"
    citations = (
        SolverCitation("Ridders79", {PublicationRole.INTRODUCES}),
        SolverCitation("Press07", {PublicationRole.DESCRIBES}),
        SolverCitation("Ganchovski26a", {PublicationRole.REPORTS_RESULTS}),
        SolverCitation("Gorgey25", {PublicationRole.REPORTS_RESULTS}),
    )
    config_presentations = (
        SolverConfigPresentation(
            solver_kwargs={"variant": RiddersVariant.STANDARD_STOPPING_CRITERION},
            readable_name="Ridders",
            core_short_name="Ridders",
            core_group=CoreSolverGroup.OTHER,
            summary=(
                r"Ridders' method (Ridders, 1979), which ends once the interval is at most $2 \cdot "
                r"x_{\text{tol}}$ wide, the stopping criterion of sunnbear's bracketing solvers."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"variant": RiddersVariant.SCIPY},
            readable_name="Ridders (SciPy stopping)",
            summary=(
                "Ridders' method with the step limit and the stopping criterion of SciPy's ridder: it ends once "
                r"the interval is narrower than $x_{\text{tol}}$, and returns the last evaluated x-value."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"variant": RiddersVariant.COMMONS_MATH},
            readable_name="Ridders (ACM stopping)",
            summary=(
                "Ridders' method with the stopping criterion of Apache Commons Math's RiddersSolver: it ends once "
                r"2 successive iterates lie at most $x_{\text{tol}}$ apart, and returns the last evaluated "
                "x-value."
            ),
        ),
    )
