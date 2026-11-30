"""Characterization, the third stage of the benchmark suite pipeline, computes the features of each valid candidate.

The stage also computes each candidate's empirical difficulty index (EDI).

- `CharacterizationStage`, in `stage`, is the stage;
- `CandidateCharacterizationTask`, in `task`, computes each candidate's `CandidateCharacterizationResult` in a worker.
"""

from .stage import CharacterizationStage
from .task import CandidateCharacterizationResult, CandidateCharacterizationTask
