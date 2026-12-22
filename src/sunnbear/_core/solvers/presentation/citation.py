"""`SolverCitation` names 1 publication that a solver cites, by its citation key, with the publication's roles."""

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum


# ==================================================================================================
#  SolverCitation
# ==================================================================================================
@dataclass(frozen=True, init=False)
class SolverCitation:
    """`SolverCitation` names 1 publication that a solver cites, by its citation key, and the publication's roles.

    The citation holds the key only: `SolverConfigInspection` finds the publication itself, a `Publication`, through
    `PublicationRegistry`, so the solver packages don't depend on the CSL-JSON files of the publications.

    Attributes:
        citation_key: The publication's citation key, such as "Brent71", the ``id`` of its CSL-JSON item.
        roles: The publication's roles for the solver, at least 1.
    """

    citation_key: str
    roles: frozenset["PublicationRole"]

    def __init__(self, citation_key: str, roles: Iterable["PublicationRole"]) -> None:
        """Build the citation of `citation_key` with `roles`, which may be any collection, such as a set literal.

        Raises:
            ValueError: If `roles` is empty.
        """
        object.__setattr__(self, "citation_key", citation_key)
        object.__setattr__(self, "roles", frozenset(roles))
        if not self.roles:
            raise ValueError(f"SolverCitation: the citation of {self.citation_key!r} has no role.")


# ==================================================================================================
#  PublicationRole
# ==================================================================================================
class PublicationRole(StrEnum):
    """`PublicationRole` says why a solver cites a publication; a citation has 1 or more roles."""

    # The publication presents the method that the solver implements; a citation with this role leaves out
    # REPORTS_RESULTS, even where the same publication reports results of the method. A solver, or a config with its
    # own citations, has at most 1 such publication.
    INTRODUCES = "introduces"
    # The publication presents an earlier method, and the solver's method modifies that method or uses one of its
    # steps. The earlier method can also be an earlier version of the solver's method. The publication is not later
    # than the one that introduces the solver's method.
    PRECEDES = "precedes"
    # The publication states the solver's method, or it is code that the solver ports. A publication that states the
    # method can be a textbook, or an article that appeared after the one that introduces the method.
    DESCRIBES = "describes"
    # The publication gives results of the method, such as evaluation counts.
    REPORTS_RESULTS = "reports results"
