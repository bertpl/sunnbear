"""This package holds the stages of the benchmark suite pipeline, 1 module or subpackage per stage.

The name of each stage's module or subpackage is its stage's `PipelineStageId`, so the names sort in run order.
"""

from .s1_candidate_generation import CandidateGenerationStage
from .s2_candidate_validation import MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO, CandidateValidationStage
from .s3_characterization import CharacterizationStage
from .s4_suite_selection import SuiteSelectionStage
from .s5_suite_detailed_results import SuiteDetailedResultsStage
