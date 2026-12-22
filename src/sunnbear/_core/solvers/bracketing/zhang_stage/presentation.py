"""This module declares the presentation of `ZhangStage`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import ZhangStage
from .variant import ZhangStageVariant


class ZhangStagePresentation(SolverPresentation, solver=ZhangStage):
    """`ZhangStagePresentation` declares what a reader sees of `ZhangStage` and its configs."""

    readable_name = "Zhang-Stage"
    citations = (
        SolverCitation("Stage13", {PublicationRole.INTRODUCES}),
        SolverCitation("Brent71", {PublicationRole.PRECEDES}),
        SolverCitation("Zhang11", {PublicationRole.PRECEDES}),
    )
    config_presentations = (
        SolverConfigPresentation(
            solver_kwargs={"variant": ZhangStageVariant.MIDPOINT_ONLY},
            readable_name="Zhang-Stage (midpoint only)",
            core_short_name="Zhang-Stage",
            core_group=CoreSolverGroup.BRENT_AND_SIMPLIFICATIONS,
            summary=(
                "Zhang's method (Zhang, 2011) as corrected by Stage (2013): each iteration evaluates the midpoint, and "
                "then an x-value from inverse quadratic interpolation. Where that x-value lies outside the interval, "
                "the iteration evaluates only the midpoint."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"variant": ZhangStageVariant.BISECTION},
            readable_name="Zhang-Stage (bisection)",
            summary=(
                "Zhang's method (Zhang, 2011) as corrected by Stage (2013): each iteration evaluates the midpoint, and "
                "then an x-value from inverse quadratic interpolation. Where that x-value lies outside the interval, "
                "the iteration instead bisects the half that holds the root."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"variant": ZhangStageVariant.SECANT},
            readable_name="Zhang-Stage (secant)",
            summary=(
                "Zhang's method (Zhang, 2011) as corrected by Stage (2013): each iteration evaluates the midpoint, and "
                "then an x-value from inverse quadratic interpolation. Where that x-value lies outside the interval, "
                "the iteration instead takes a secant step on the half that holds the root."
            ),
        ),
    )
