"""`PipelineMode` sets how much work the stages of the benchmark suite pipeline do."""

from enum import Enum

from .diversity_features import FeatureFidelity
from .selection import DEFAULT_SELECTION_SEC_PER_CANDIDATE


# ==================================================================================================
#  PipelineMode
# ==================================================================================================
class PipelineMode(Enum):
    """A `PipelineMode` sets how much work the pipeline's stages do.

    Each member sets the work of 1 kind of run:

    - `PRODUCTION` builds the benchmark suites;
    - `DRAFT` takes a fraction of a production run's time, so that a maintainer can rerun the pipeline often.

    A setting belongs to the mode only when it sets how much work a stage does. The selection rules, such as the
    objective of `select_diverse_problem_ids`, are the same in every mode.

    Attributes:
        characterization_stage_fidelity: The `FeatureFidelity` of `CharacterizationStage`.
        selection_sec_per_candidate: The time per candidate of max-div's search in `select_diverse_problem_ids`.
    """

    PRODUCTION = (FeatureFidelity.PRODUCTION, DEFAULT_SELECTION_SEC_PER_CANDIDATE)
    DRAFT = (FeatureFidelity.DRAFT, DEFAULT_SELECTION_SEC_PER_CANDIDATE / 10)

    def __init__(self, characterization_stage_fidelity: FeatureFidelity, selection_sec_per_candidate: float) -> None:
        """Store the parts of the member's value as the mode's attributes."""
        self.characterization_stage_fidelity = characterization_stage_fidelity
        self.selection_sec_per_candidate = selection_sec_per_candidate
