"""Characterization, the third stage of the benchmark suite pipeline, computes each valid candidate's features and EDI.

- `CharacterizationStage`, in `stage`, is the stage;
- `CandidateCharacterizationTask`, in `task`, computes each candidate's `CandidateCharacterizationResult` in a worker.
"""

from .stage import CharacterizationStage
from .task import CandidateCharacterizationResult, CandidateCharacterizationTask
