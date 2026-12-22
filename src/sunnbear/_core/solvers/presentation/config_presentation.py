"""`SolverConfigPresentation` declares what a reader sees of 1 config of a solver."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from sunnbear._core.solvers.core import SolverConfig

from .citation import SolverCitation
from .core_solver_group import CoreSolverGroup


# ==================================================================================================
#  SolverConfigPresentation
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class SolverConfigPresentation:
    """`SolverConfigPresentation` declares what a reader sees of 1 config of a solver: its names, summary and citations.

    A `SolverPresentation` holds 1 config presentation per config of its solver, and matches each to its config by
    `solver_kwargs`.

    Attributes:
        solver_kwargs: The init arguments of the presented config, as its `SolverConfig` declares them; empty for a
            solver with 1 config without arguments.
        readable_name: The config's short name for a reader, such as "TOMS 748 (k=1)", unique among the built-in
            configs. The name need not explain the config: `summary` explains the config.
        summary: One sentence that tells a reader exactly what the config is, in sunnbear's LaTeX notation
            (`LatexTemplate`), with its math as ``$…$``.
        core_short_name: The config's short name for a reader, such as "TOMS 748", for plots and lists that show only
            the core configs: the configs whose role is used to characterize the test problems. Every core config
            sets it, and no other config does; the name is unique among the core configs. The name can leave out the
            part of `readable_name` that tells the config apart from the solver's other configs, as "TOMS 748" leaves
            out the "(k=1)" of "TOMS 748 (k=1)".
        core_group: The group in which a consumer shows the config among the core configs, such as
            `CoreSolverGroup.BRENT_AND_SIMPLIFICATIONS`. Every core config sets it, and no other config does.
        citations: The config's own citations, which replace its solver's, or None (default) for a config whose
            citations are its solver's.
    """

    solver_kwargs: Mapping[str, object] = field(default_factory=dict)
    readable_name: str
    summary: str
    core_short_name: str | None = None
    core_group: CoreSolverGroup | None = None
    citations: tuple[SolverCitation, ...] | None = None

    def has_solver_kwargs_of(self, config: SolverConfig) -> bool:
        """Return whether this config presentation and `config` have equal `solver_kwargs`.

        A `SolverPresentation` matches its config presentations to its solver's configs by this test.
        """
        return dict(self.solver_kwargs) == dict(config.solver_kwargs)

    def validate_core_declarations(self, config: SolverConfig) -> None:
        """Raise ValueError unless ``core_short_name`` and ``core_group`` are set for a core config, and for no other.

        An empty ``core_short_name`` raises for every config: a core config needs a name, and any other config leaves
        it None.
        """
        is_core = config.role.is_used_for_problem_characterization
        if is_core and not (self.core_short_name or "").strip():
            raise ValueError(f"SolverConfigPresentation: the core config {config.solver_id} needs a core_short_name.")
        elif not is_core and self.core_short_name is not None:
            raise ValueError(
                f"SolverConfigPresentation: only a core config sets core_short_name, not {config.solver_id}."
            )
        elif is_core and self.core_group is None:
            raise ValueError(f"SolverConfigPresentation: the core config {config.solver_id} needs a core_group.")
        elif not is_core and self.core_group is not None:
            raise ValueError(f"SolverConfigPresentation: only a core config sets core_group, not {config.solver_id}.")
