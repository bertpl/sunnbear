"""`PipelineFidelity` sets how much work the stages of the benchmark suite pipeline do."""

import argparse
from enum import Enum

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize

from .diversity_features import CharacterizationSettings
from .snuffled_analysis import SnuffledAnalysisBudget


# ==================================================================================================
#  PipelineFidelity
# ==================================================================================================
class PipelineFidelity(Enum):
    """A `PipelineFidelity` sets how much work a run of the pipeline does, and so how long the run takes.

    Each member serves 1 kind of run:

    - `HIGH` builds the benchmark suites that a release ships as final, in a run of about a day;
    - `MEDIUM` builds the benchmark suites in an overnight run, with fewer solves and snuffled analyses per candidate
      and a shorter suite selection than `HIGH`;
    - `LOW` takes a fraction of a `MEDIUM` run's time, so that a maintainer can rerun the pipeline often.

    Each member's settings are calibrated for the time that a run over a catalog of about 100k valid test problems
    takes, with characterization and suite selection taking about equal shares.

    No setting of a member is lower than the same setting of the next lower fidelity. Each member sets the work of a
    whole run, so it does not map onto the member of `SnuffledAnalysisBudget` with the same name.

    A setting belongs to the fidelity only when it sets how much work a stage does. The selection rules, such as the
    objective of `select_diverse_problem_ids`, are the same at every fidelity.

    Attributes:
        characterization_settings: The `CharacterizationSettings` of `CharacterizationStage`.
        selection_iterations_per_candidate: The iterations of each max-div worker per candidate of a search's pool, over
            the whole search, in `select_diverse_problem_ids`.
    """

    HIGH = (
        CharacterizationSettings(
            solver_mc_size=MCTuplesSize.SIZE_1024,
            snuffled_mc_size=MCTuplesSize.SIZE_64,
            snuffled_budget=SnuffledAnalysisBudget.HIGH,
        ),
        150,
    )
    MEDIUM = (
        CharacterizationSettings(
            solver_mc_size=MCTuplesSize.SIZE_256,
            snuffled_mc_size=MCTuplesSize.SIZE_16,
            snuffled_budget=SnuffledAnalysisBudget.HIGH,
        ),
        50,
    )
    LOW = (
        CharacterizationSettings(
            solver_mc_size=MCTuplesSize.SIZE_64,
            snuffled_mc_size=MCTuplesSize.SIZE_16,
            snuffled_budget=SnuffledAnalysisBudget.LOW,
        ),
        5,
    )

    def __init__(
        self, characterization_settings: CharacterizationSettings, selection_iterations_per_candidate: int
    ) -> None:
        """Store the parts of the member's value as the fidelity's attributes."""
        self.characterization_settings = characterization_settings
        self.selection_iterations_per_candidate = selection_iterations_per_candidate

    @property
    def cli_name(self) -> str:
        """Return the fidelity's name on the command line: the member's name in lower case."""
        return self.name.lower()

    @classmethod
    def add_cli_argument(cls, parser: argparse.ArgumentParser) -> None:
        """Add the ``--fidelity`` argument to `parser`; `from_cli_name` turns its value into a fidelity."""
        parser.add_argument(
            "--fidelity",
            type=str.lower,
            choices=[fidelity.cli_name for fidelity in cls],
            default=cls.LOW.cli_name,
            help="how much work the stages do (default: %(default)s)",
        )

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_cli_name(cls, cli_name: str) -> "PipelineFidelity":
        """Return the fidelity whose `cli_name` is `cli_name`."""
        return cls[cli_name.upper()]
