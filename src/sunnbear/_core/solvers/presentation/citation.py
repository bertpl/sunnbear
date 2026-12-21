"""`SolverCitation` names 1 publication that a solver cites, by its citation key, with the roles that it plays."""

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum


# ==================================================================================================
#  PublicationRole
# ==================================================================================================
class PublicationRole(StrEnum):
    """`PublicationRole` says why a solver cites a publication; a citation has 1 or more roles."""

    # The publication presents the method that the solver implements; its own results of the method need no second
    # role. A solver, or a config with its own citations, has at most 1 such publication.
    INTRODUCES = "introduces"
    # The publication states the method or a part of it: a textbook that the solver follows, an earlier version of
    # the method, a step that the method borrows, or code that the solver ports.
    DESCRIBES = "describes"
    # The publication gives results of the method, such as evaluation counts.
    REPORTS_RESULTS = "reports results"


# ==================================================================================================
#  SolverCitation
# ==================================================================================================
@dataclass(frozen=True, init=False)
class SolverCitation:
    """`SolverCitation` names 1 publication that a solver cites, by its citation key, and the roles that it plays.

    The citation holds the key only: `SolverConfigInspection` finds the publication itself, a `Publication`, through
    `PublicationRegistry`, so the solvers depend on no publication's file.

    Attributes:
        citation_key: The publication's citation key, such as "Brent71", the ``id`` of its CSL-JSON item.
        roles: The roles that the publication plays for the solver, at least 1.
    """

    citation_key: str
    roles: frozenset[PublicationRole]

    def __init__(self, citation_key: str, roles: Iterable[PublicationRole]) -> None:
        """Build the citation of `citation_key` with `roles`, which may be any collection, such as a set literal.

        Raises:
            ValueError: If `roles` is empty.
        """
        object.__setattr__(self, "citation_key", citation_key)
        object.__setattr__(self, "roles", frozenset(roles))
        if not self.roles:
            raise ValueError(f"SolverCitation: the citation of {self.citation_key!r} has no role.")

    @property
    def introduces(self) -> bool:
        """Return whether the cited publication introduces the solver's method."""
        return PublicationRole.INTRODUCES in self.roles
