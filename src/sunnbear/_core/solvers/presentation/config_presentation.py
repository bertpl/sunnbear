"""`SolverConfigPresentation` declares what a reader sees of 1 config of a solver."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from sunnbear._core.solvers.core import SolverConfig

from .citation import SolverCitation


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
            the core configs: the configs whose role is used to characterize the test problems. Set exactly on the
            core configs, and unique among them. The name can leave out the part of `readable_name` that tells the
            config apart from the solver's other configs, as "TOMS 748" leaves out the "(k=1)" of "TOMS 748 (k=1)".
        citations: The config's own citations, which replace its solver's, or None (default) for a config whose
            citations are its solver's.
    """

    solver_kwargs: Mapping[str, object] = field(default_factory=dict)
    readable_name: str
    summary: str
    core_short_name: str | None = None
    citations: tuple[SolverCitation, ...] | None = None

    def is_presentation_of(self, config: SolverConfig) -> bool:
        """Return whether `config` is the config of this presentation: whether their `solver_kwargs` are equal."""
        return dict(self.solver_kwargs) == dict(config.solver_kwargs)
