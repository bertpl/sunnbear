"""This module declares the presentation of `Ellithy`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import Ellithy
from .variant import EllithyVariant


class EllithyPresentation(SolverPresentation, solver=Ellithy):
    """`EllithyPresentation` declares what a reader sees of `Ellithy` and its configs."""

    readable_name = "Ellithy"
    citations = (SolverCitation("Ellithy26", {PublicationRole.INTRODUCES}),)
    config_presentations = (
        SolverConfigPresentation(
            solver_kwargs={"variant": EllithyVariant.BF},
            readable_name="Ellithy Opt.BF",
            summary=(
                "Opt.BF of Ellithy (2026): each iteration bisects the interval, then takes a false-position step."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"variant": EllithyVariant.BFMS},
            readable_name="Ellithy Opt.BFMS",
            summary=(
                "Opt.BFMS of Ellithy (2026): each iteration bisects the interval, takes a false-position step, "
                "then a modified-secant step."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"variant": EllithyVariant.TF},
            readable_name="Ellithy Opt.TF",
            summary=(
                "Opt.TF of Ellithy (2026): each iteration trisects the interval, then takes a false-position step."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"variant": EllithyVariant.TFMS},
            readable_name="Ellithy Opt.TFMS",
            summary=(
                "Opt.TFMS of Ellithy (2026): each iteration trisects the interval, takes a false-position step, "
                "then a modified-secant step."
            ),
        ),
    )
