"""`PipelineFidelity` sets how much work the stages of the benchmark suite pipeline do."""

from enum import Enum

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize
from sunnbear._core.benchmark.suites.pipeline.snuffled_analysis import SnuffledAnalysisBudget

from .diversity_features import CharacterizationSettings
from .selection import DEFAULT_SELECTION_SEC_PER_CANDIDATE


# ==================================================================================================
#  PipelineFidelity
# ==================================================================================================
class PipelineFidelity(Enum):
    """A `PipelineFidelity` sets how much work a run of the pipeline does, and so how long the run takes.

    Each member serves 1 kind of run:

    - `HIGH` builds the benchmark suites that a release ships as final, in a run of about a day;
    - `MEDIUM` builds them in an overnight run;
    - `LOW` takes a fraction of that time, so that a maintainer can rerun the pipeline often.

    Each member's settings are calibrated for the run time of a catalog of about 100k valid test problems, with
    characterization and suite selection taking about equal shares. The members are levels of a whole run's cost: they
    do not map onto `SnuffledAnalysisBudget`'s members of the same names.

    A setting belongs to the fidelity only when it sets how much work a stage does. The selection rules, such as the
    objective of `select_diverse_problem_ids`, are the same at every fidelity.

    Attributes:
        characterization_settings: The `CharacterizationSettings` of `CharacterizationStage`.
        selection_sec_per_candidate: The time per candidate of max-div's searches in `select_diverse_problem_ids`.
    """

    HIGH = (
        CharacterizationSettings(
            solver_mc_size=MCTuplesSize.SIZE_1024,
            snuffled_mc_size=MCTuplesSize.SIZE_64,
            snuffled_budget=SnuffledAnalysisBudget.HIGH,
        ),
        DEFAULT_SELECTION_SEC_PER_CANDIDATE,
    )
    MEDIUM = (
        CharacterizationSettings(
            solver_mc_size=MCTuplesSize.SIZE_256,
            snuffled_mc_size=MCTuplesSize.SIZE_16,
            snuffled_budget=SnuffledAnalysisBudget.HIGH,
        ),
        0.065,
    )
    LOW = (
        CharacterizationSettings(
            solver_mc_size=MCTuplesSize.SIZE_64,
            snuffled_mc_size=MCTuplesSize.SIZE_16,
            snuffled_budget=SnuffledAnalysisBudget.LOW,
        ),
        0.01,
    )

    def __init__(self, characterization_settings: CharacterizationSettings, selection_sec_per_candidate: float) -> None:
        """Store the parts of the member's value as the fidelity's attributes."""
        self.characterization_settings = characterization_settings
        self.selection_sec_per_candidate = selection_sec_per_candidate
