"""This module declares the presentation of `ModAB` and `ModABSafeguarded`: names, summaries and citations."""

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
)

# Defining a presentation checks it against its solver's registered configs, so they are registered first
from . import configs  # noqa: F401
from .modab import ModAB
from .modab_safeguarded import ModABSafeguarded


class ModABPresentation(SolverPresentation, solver=ModAB):
    """`ModABPresentation` declares what a reader sees of `ModAB` and its configs."""

    readable_name = "modAB"
    citations = (
        SolverCitation("Ganchovski26a", {PublicationRole.INTRODUCES}),
        SolverCitation("Anderson73", {PublicationRole.PRECEDES}),
        SolverCitation("Ganchovski23", {PublicationRole.PRECEDES}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="modAB",
            summary=(
                "The modified Anderson-Björck method of Ganchovski et al. (2026), which switches between "
                "bisection and the Anderson-Björck method, ported from the article's C# code."
            ),
        ),
    )


class ModABSafeguardedPresentation(SolverPresentation, solver=ModABSafeguarded):
    """`ModABSafeguardedPresentation` declares what a reader sees of `ModABSafeguarded` and its configs."""

    readable_name = "modAB, safeguarded"
    citations = (
        SolverCitation("Tomov26", {PublicationRole.INTRODUCES}),
        SolverCitation("Anderson73", {PublicationRole.PRECEDES}),
        SolverCitation("Ganchovski23", {PublicationRole.PRECEDES}),
        SolverCitation("Ganchovski26a", {PublicationRole.PRECEDES}),
        SolverCitation("Ganchovski26b", {PublicationRole.DESCRIBES}),
    )
    config_presentations = (
        SolverConfigPresentation(
            readable_name="modAB, safeguarded",
            summary=(
                "The safeguarded modified Anderson-Björck method of Tomov and Ganchovski (2026), which corrects 2 "
                "defects of the modAB code and changes its rule for falling back to bisection, ported from the "
                "authors' C# code."
            ),
        ),
    )
