"""`SolverConfigInspection` gathers what a reader sees of 1 solver config."""

import math
from dataclasses import dataclass

from sunnbear._core.publications import Publication, PublicationRegistry
from sunnbear._core.solvers.core import SolverConfig, SolverConfigRegistry
from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverConfigPresentation,
    SolverPresentation,
    SolverPresentationRegistry,
)


# ==================================================================================================
#  SolverConfigInspection
# ==================================================================================================
class SolverConfigInspection:
    """`SolverConfigInspection` gathers what a reader sees of 1 solver config, for a consumer such as a website.

    The inspection computes nothing itself: the texts and citations come from the presentation of the config's solver,
    and each cited publication from `PublicationRegistry`.
    """

    def __init__(self, config: SolverConfig) -> None:
        """Build the inspection of `config`.

        Raises:
            ValueError: If the config's solver has no presentation, or that presentation presents no such config.
        """
        solver_presentation = SolverPresentationRegistry.presentation_of(config.solver_cls)
        if solver_presentation is None:
            raise ValueError(
                f"{config.solver_cls.__name__} has no presentation, so {config.solver_id} cannot be inspected."
            )
        self._config = config
        self._solver_presentation: SolverPresentation = solver_presentation
        self._config_presentation: SolverConfigPresentation = solver_presentation.config_presentation_of(config)

    # --------------------------------------------------------------------------
    #  The config and its texts
    # --------------------------------------------------------------------------
    @property
    def config(self) -> SolverConfig:
        """Return the inspected config."""
        return self._config

    @property
    def solver_readable_name(self) -> str:
        """Return the name of the config's solver for a reader, such as "TOMS 748"."""
        return self._solver_presentation.readable_name

    @property
    def readable_name(self) -> str:
        """Return the config's name for a reader, such as "TOMS 748 (k=1)"."""
        return self._config_presentation.readable_name

    @property
    def summary(self) -> str:
        """Return the sentence that tells a reader what the config is, in sunnbear's LaTeX notation."""
        return self._config_presentation.summary

    @property
    def core_short_name(self) -> str | None:
        """Return the config's short name for lists of the core configs, such as "TOMS 748", or None.

        A core config is a config whose role is used to characterize the test problems; any other config has no core
        short name.
        """
        return self._config_presentation.core_short_name

    @property
    def core_group(self) -> CoreSolverGroup | None:
        """Return the group in which to show the config among the core configs, or None if it is not a core config."""
        return self._config_presentation.core_group

    # --------------------------------------------------------------------------
    #  Publications
    # --------------------------------------------------------------------------
    @property
    def cited_publications(self) -> tuple["CitedPublication", ...]:
        """Return the publications that the config cites, each with its roles, in the order of the citations.

        A config's citations are its solver's, or its own where its `SolverConfigPresentation` declares them.

        Raises:
            KeyError: If a citation's key names no shipped publication.
        """
        return tuple(
            CitedPublication(
                publication=PublicationRegistry.publication_of(citation.citation_key), roles=citation.roles
            )
            for citation in self._solver_presentation.citations_of(self._config)
        )

    @property
    def introducing_publication(self) -> Publication | None:
        """Return the publication that introduces the config's method, or None.

        A method that no cited publication introduces, such as bisection, has None.

        Raises:
            KeyError: If a citation's key names no shipped publication.
        """
        for cited in self.cited_publications:
            if PublicationRole.INTRODUCES in cited.roles:
                return cited.publication
        return None

    # --------------------------------------------------------------------------
    #  All core configs
    # --------------------------------------------------------------------------
    @classmethod
    def core_configs_by_group(cls) -> dict[CoreSolverGroup, tuple[SolverConfig, ...]]:
        """Return the core configs of each group, with the groups and their configs in the order to show them.

        The groups stand in the order of `CoreSolverGroup`. The configs of a group stand in the order of the year in
        which their method was introduced, and those of the same year in the order of `SolverConfigRegistry.configs`.
        A config whose method has no known year of introduction comes after the others of its group.
        """
        inspections = [
            cls(config) for config in SolverConfigRegistry.configs() if config.role.is_used_for_problem_characterization
        ]
        inspections.sort(key=cls._year_of_introduction)
        return {
            group: tuple(inspection.config for inspection in inspections if inspection.core_group is group)
            for group in CoreSolverGroup
        }

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _year_of_introduction(self) -> float:
        """Return the year of the publication that introduces the config's method, or infinity if there is none.

        Infinity sorts a config without such a publication, or whose publication has no year, after the others.
        """
        publication = self.introducing_publication
        if publication is None or publication.year is None:
            return math.inf
        else:
            return publication.year


# ==================================================================================================
#  CitedPublication
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class CitedPublication:
    """`CitedPublication` holds 1 publication that a solver config cites, and the publication's roles.

    Attributes:
        publication: The cited publication.
        roles: The publication's roles for the config, at least 1.
    """

    publication: Publication
    roles: frozenset[PublicationRole]
