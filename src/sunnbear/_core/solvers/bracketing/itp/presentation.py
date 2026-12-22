"""This module declares the presentation of `ITP`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .solver import ITP
from .variant import ITPVariant


class ITPPresentation(SolverPresentation, solver=ITP):
    """`ITPPresentation` declares what a reader sees of `ITP` and its configs."""

    readable_name = "ITP"
    citations = (SolverCitation("Oliveira21", {PublicationRole.INTRODUCES}),)
    config_presentations = (
        SolverConfigPresentation(
            solver_kwargs={"n_slack": 0, "variant": ITPVariant.PAPER_EXPERIMENTS},
            readable_name="ITP (modified, n₀=0)",
            core_short_name="ITP",
            core_group=CoreSolverGroup.BOUNDED_CONVERGENCE,
            summary=(
                "The ITP method of Oliveira and Takahashi (2020), with $n_0 = 0$ and the numerical tolerance "
                "measure of the authors' code for the article's experiments, which lowers the projection radius "
                r"$r$ to $\max(0.99 \cdot r - x_{\text{tol}}/2, 0)$."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"n_slack": 0, "variant": ITPVariant.PAPER_PSEUDOCODE},
            readable_name="ITP (n₀=0)",
            summary=(
                "The ITP method of Oliveira and Takahashi (2020), as the pseudocode of the article's Appendix B "
                "states it, with $n_0 = 0$: in exact arithmetic, at most as many iterations as bisection."
            ),
        ),
        SolverConfigPresentation(
            solver_kwargs={"n_slack": 4, "variant": ITPVariant.PAPER_EXPERIMENTS},
            readable_name="ITP (modified, n₀=4)",
            summary=(
                "The ITP method of Oliveira and Takahashi (2020), with $n_0 = 4$, up to 4 iterations more than "
                "bisection in exact arithmetic, and the numerical tolerance measure of the authors' code for the "
                r"article's experiments, which lowers the projection radius $r$ to $\max(0.99 \cdot r - "
                r"x_{\text{tol}}/2, 0)$."
            ),
        ),
    )
