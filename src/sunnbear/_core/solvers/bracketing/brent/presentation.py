"""This module declares the presentation of `Brent`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import Brent
from .variant import BrentVariant


class BrentPresentation(SolverPresentation, solver=Brent):
    """`BrentPresentation` declares what a reader sees of `Brent` and its configs."""

    readable_name = "Brent"
    citations = (
        SolverCitation("Brent71", {PublicationRole.INTRODUCES}),
        SolverCitation("Brent73", {PublicationRole.DESCRIBES, PublicationRole.REPORTS_RESULTS}),
        SolverCitation("Bus75", {PublicationRole.DESCRIBES, PublicationRole.REPORTS_RESULTS}),
        SolverCitation("Press07", {PublicationRole.DESCRIBES}),
        SolverCitation("Alefeld95", {PublicationRole.REPORTS_RESULTS}),
        SolverCitation("Anderson73", {PublicationRole.REPORTS_RESULTS}),
        SolverCitation("Chandrupatla97", {PublicationRole.REPORTS_RESULTS}),
        SolverCitation("Ganchovski26a", {PublicationRole.REPORTS_RESULTS}),
    )
    config_presentations = (
        SolverConfigPresentation(
            solver_kwargs={"variant": BrentVariant.INVERSE_QUADRATIC},
            readable_name="Brent",
            core_short_name="Brent",
            core_group=CoreSolverGroup.BRENT_AND_SIMPLIFICATIONS,
            summary=(
                "Brent's method, as the Algol 60 procedure zero of Brent (1971), with inverse quadratic interpolation."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"variant": BrentVariant.HYPERBOLIC},
            readable_name="Brent (hyperbolic)",
            summary=(
                "Brent's method with hyperbolic interpolation in place of inverse quadratic interpolation, as "
                "SciPy's brenth."
            ),
            citations=(
                SolverCitation("Harris02", {PublicationRole.INTRODUCES}),
                SolverCitation("Brent71", {PublicationRole.PRECEDES}),
                SolverCitation("Bus75", {PublicationRole.PRECEDES}),
                SolverCitation("Harris26", {PublicationRole.DESCRIBES}),
            ),
        ),
    )
