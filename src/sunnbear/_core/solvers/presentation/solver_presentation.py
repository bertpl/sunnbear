"""`SolverPresentation` declares what a reader sees of a solver and of each of its configs."""

from collections import Counter
from typing import Any, ClassVar

from sunnbear._core.solvers.core import Solver, SolverConfig, SolverConfigRegistry

from .citation import PublicationRole, SolverCitation
from .config_presentation import SolverConfigPresentation
from .registry import SolverPresentationRegistry


# ==================================================================================================
#  SolverPresentation
# ==================================================================================================
class SolverPresentation:
    """`SolverPresentation` declares what a reader sees of 1 solver class and of each of its configs.

    A subclass names its solver with the class keyword ``solver``, and declares the solver's names and citations.
    Defining the subclass registers an instance of it with `SolverPresentationRegistry`, whose `presentation_of`
    returns that instance for the solver class::

        class TOMS748Presentation(SolverPresentation, solver=TOMS748):
            readable_name = "TOMS 748"
            citations = (SolverCitation("Alefeld95", {PublicationRole.INTRODUCES}),)
            config_presentations = (
                SolverConfigPresentation(solver_kwargs={"k": 1}, readable_name="TOMS 748 (k=1)", summary="..."),
                SolverConfigPresentation(solver_kwargs={"k": 2}, readable_name="TOMS 748 (k=2)", summary="..."),
            )

    A solver needs no presentation to be benchmarked, as a formula needs none; only a consumer that shows solvers to a
    reader, such as a website, needs it. A presentation class is defined after its solver's configs are registered,
    because defining the class checks that it presents each registered config.

    Class attributes:
        solver_cls: The class of the presented solver, taken from the class keyword ``solver``.
        readable_name: The solver's name for a reader, such as "TOMS 748".
        citations: The publications that the solver cites (`SolverCitation`), in the order in which a reader sees them;
            empty for a solver that cites none.
        config_presentations: What a reader sees of each config of the solver (`SolverConfigPresentation`), 1 per
            registered config.
    """

    solver_cls: ClassVar[type[Solver[Any]]]
    readable_name: ClassVar[str]
    citations: ClassVar[tuple[SolverCitation, ...]]
    config_presentations: ClassVar[tuple[SolverConfigPresentation, ...]]

    _REQUIRED_DECLARATIONS: ClassVar[tuple[str, ...]] = ("readable_name", "citations", "config_presentations")

    def __init_subclass__(cls, *, solver: type[Solver[Any]], **kwargs: object) -> None:
        """Validate the subclass against its solver's registered configs, and register it.

        Args:
            solver: The class of the solver that the subclass presents.
            **kwargs: The other class keywords, which are passed on to `super().__init_subclass__`.

        Raises:
            ValueError: If any of these holds:

                - the subclass leaves out a required declaration;
                - the solver's citations, or a config's own citations, cite a publication twice, or cite more than 1
                  publication that introduces the solver's method;
                - the config presentations do not present each registered config of the solver exactly once, or
                  present a config that is not registered;
                - the presentation of a core config leaves out ``core_short_name`` or ``core_group``, or has an empty
                  ``core_short_name``;
                - the presentation of any other config sets ``core_short_name`` or ``core_group``;
                - the solver already has a presentation, or another solver's core config has the same
                  ``core_short_name``.
        """
        super().__init_subclass__(**kwargs)
        cls.solver_cls = solver
        cls._validate_required_declarations()
        cls._validate_citations(cls.citations, solver.__name__)
        for config_presentation in cls.config_presentations:
            if config_presentation.citations is not None:
                cls._validate_citations(config_presentation.citations, config_presentation.readable_name)
        cls._validate_config_presentations()
        SolverPresentationRegistry.register_presentation(cls)

    # --------------------------------------------------------------------------
    #  Configs
    # --------------------------------------------------------------------------
    def config_presentation_of(self, config: SolverConfig) -> SolverConfigPresentation:
        """Return the presentation of `config`, 1 of the solver's configs.

        Raises:
            ValueError: If `config` is not a config of this presentation's solver, or no config presentation presents
                it, as for a config registered after this presentation was defined.
        """
        matching_presentations = [
            presentation for presentation in self.config_presentations if presentation.has_solver_kwargs_of(config)
        ]
        if config.solver_cls is not self.solver_cls:
            raise ValueError(f"{config.solver_id} is not a config of {self.solver_cls.__name__}.")
        elif not matching_presentations:
            raise ValueError(f"{type(self).__name__} has no presentation of {config.solver_id}.")
        else:
            return matching_presentations[0]

    def citations_of(self, config: SolverConfig) -> tuple[SolverCitation, ...]:
        """Return the citations of `config`: its own where its presentation declares them, else its solver's."""
        config_citations = self.config_presentation_of(config).citations
        if config_citations is not None:
            return config_citations
        else:
            return self.citations

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @classmethod
    def _validate_required_declarations(cls) -> None:
        """Raise ValueError if the subclass leaves out a declaration that `_REQUIRED_DECLARATIONS` names."""
        missing_declarations = [name for name in cls._REQUIRED_DECLARATIONS if not hasattr(cls, name)]
        if missing_declarations:
            raise ValueError(f"{cls.__name__} must declare {', '.join(missing_declarations)}.")

    @staticmethod
    def _validate_citations(citations: tuple[SolverCitation, ...], owner_name: str) -> None:
        """Raise ValueError if `citations` cites a publication twice, or more than 1 publication that introduces it.

        Args:
            citations: A solver's citations, or a config's own.
            owner_name: The name of the solver or config, for the error message.
        """
        repeated_keys = [key for key, count in Counter(c.citation_key for c in citations).items() if count > 1]
        if repeated_keys:
            raise ValueError(f"The citations of {owner_name} cite {', '.join(repeated_keys)} more than once.")
        introducing_keys = [
            citation.citation_key for citation in citations if PublicationRole.INTRODUCES in citation.roles
        ]
        if len(introducing_keys) > 1:
            raise ValueError(
                f"The citations of {owner_name} cite more than 1 publication that introduces the method: "
                f"{', '.join(introducing_keys)}."
            )

    @classmethod
    def _validate_config_presentations(cls) -> None:
        """Raise ValueError unless the config presentations present each registered config once, and no other config.

        Each config presentation also checks its ``core_short_name`` and ``core_group`` against its config.
        """
        configs = [config for config in SolverConfigRegistry.configs() if config.solver_cls is cls.solver_cls]
        for config in configs:
            matching_presentations = [
                presentation for presentation in cls.config_presentations if presentation.has_solver_kwargs_of(config)
            ]
            if len(matching_presentations) != 1:
                raise ValueError(
                    f"{cls.__name__} presents {config.solver_id} {len(matching_presentations)} times, not once."
                )
            matching_presentations[0].validate_core_declarations(config)
        unregistered_config_names = [
            presentation.readable_name
            for presentation in cls.config_presentations
            if not any(presentation.has_solver_kwargs_of(config) for config in configs)
        ]
        if unregistered_config_names:
            raise ValueError(
                f"{cls.__name__} presents configs that are not registered: {', '.join(unregistered_config_names)}."
            )
