"""`SolverPresentationRegistry` finds the presentation of a solver class."""

from typing import TYPE_CHECKING, Any, ClassVar

from sunnbear._core.solvers.core import Solver

# type-only: solver_presentation imports this module at runtime, so a runtime import would be circular
if TYPE_CHECKING:
    from .solver_presentation import SolverPresentation


# ==================================================================================================
#  SolverPresentationRegistry
# ==================================================================================================
class SolverPresentationRegistry:
    """`SolverPresentationRegistry` finds the presentation of a solver class.

    `SolverPresentation.__init_subclass__` calls `register_presentation`, so the registry holds a solver's presentation
    as soon as the module that defines the presentation is imported. A shipped solver's package imports its
    presentation module after its configs module.
    """

    _presentations_by_solver_cls: ClassVar[dict[type[Solver[Any]], "SolverPresentation"]] = {}

    @classmethod
    def register_presentation(cls, presentation_cls: "type[SolverPresentation]") -> None:
        """Instantiate a presentation class and register it for its solver's class.

        Raises:
            ValueError: If the solver's class already has a registered presentation, or if a config presentation has
                the ``core_short_name`` of another solver's config presentation.
        """
        solver_cls = presentation_cls.solver_cls
        existing_presentation = cls._presentations_by_solver_cls.get(solver_cls)
        if existing_presentation is not None:
            raise ValueError(
                f"{solver_cls.__name__} has 2 presentations: {type(existing_presentation).__name__} and "
                f"{presentation_cls.__name__}."
            )
        core_short_names = {
            config_presentation.core_short_name
            for presentation in cls._presentations_by_solver_cls.values()
            for config_presentation in presentation.config_presentations
            if config_presentation.core_short_name is not None
        }
        for config_presentation in presentation_cls.config_presentations:
            if config_presentation.core_short_name in core_short_names:
                raise ValueError(
                    f"{presentation_cls.__name__}: another solver's core config already has the core_short_name "
                    f"{config_presentation.core_short_name!r}."
                )
        cls._presentations_by_solver_cls[solver_cls] = presentation_cls()

    @classmethod
    def presentation_of(cls, solver_cls: type[Solver[Any]]) -> "SolverPresentation | None":
        """Return the presentation of `solver_cls`, or None for a solver class that has none."""
        return cls._presentations_by_solver_cls.get(solver_cls)

    @classmethod
    def presentations(cls) -> "tuple[SolverPresentation, ...]":
        """Return every registered presentation, sorted by the name of its solver class."""
        return tuple(
            presentation
            for _, presentation in sorted(cls._presentations_by_solver_cls.items(), key=lambda item: item[0].__name__)
        )
