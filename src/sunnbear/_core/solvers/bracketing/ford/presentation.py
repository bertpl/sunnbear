"""This module declares the presentation of `Ford`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import Ford
from .variant import FordVariant


class FordPresentation(SolverPresentation, solver=Ford):
    """`FordPresentation` declares what a reader sees of `Ford` and its configs."""

    readable_name = "Ford"
    citations = (
        SolverCitation("Ford97", {PublicationRole.INTRODUCES}),
        SolverCitation("Anderson73", {PublicationRole.DESCRIBES}),
    )
    config_presentations = (
        SolverConfigPresentation(
            solver_kwargs={"variant": FordVariant.METHOD_1},
            readable_name="Ford (Method 1)",
            summary=(
                "Method 1 of Ford (1997): regula falsi that multiplies the function value of an interval bound "
                "that it keeps twice in a row by a ratio of 2 slopes, whose denominator is the slope at the "
                "oldest of the last 3 iterates of the quadratic through them."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"variant": FordVariant.METHOD_3},
            readable_name="Ford (Method 3)",
            summary=(
                "Method 3 of Ford (1997): regula falsi that multiplies the function value of an interval bound "
                "that it keeps twice in a row by a ratio of 2 slopes, whose denominator is the slope of the "
                "secant through the oldest and the newest of the last 3 iterates."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"variant": FordVariant.METHOD_4},
            readable_name="Ford (Method 4)",
            summary=(
                "Method 4 of Ford (1997): regula falsi that multiplies the function value of an interval bound "
                "that it keeps twice in a row by a ratio of 2 slopes, whose denominator is the slope of the "
                "secant through the oldest 2 of the last 3 iterates."
            ),
        ),
    )
