"""`CharacterizationStage` computes each valid candidate's raw features and empirical difficulty index (EDI)."""

from typing import TYPE_CHECKING

import numpy as np

from sunnbear._core.benchmark.suites.pipeline.core import PipelineProgressTracker, PipelineStage, PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.diversity_features import (
    CharacterizationSettings,
    DiversityFeatureFactory,
    FeatureMatrix,
)
from sunnbear._core.benchmark.suites.pipeline.state import CharacterizationResults, CharacterizationStateAccessor
from sunnbear._core.utils.worker_pool import WorkerPool

from .task import CandidateCharacterizationResult, CandidateCharacterizationTask

if TYPE_CHECKING:
    from sunnbear._core.problems.core import ProblemId


# ==================================================================================================
#  CharacterizationStage
# ==================================================================================================
class CharacterizationStage(PipelineStage[CharacterizationStateAccessor]):
    """`CharacterizationStage` computes each valid candidate's raw features, and rejects those whose solves fail.

    The stage runs on every candidate that validation keeps, and stores, as `CharacterizationResults`, for the
    candidates that the stage keeps:

    - their raw features;
    - the scale of each feature block, fitted on the kept candidates; suite selection selects from these same
      candidates;
    - their empirical difficulty index (EDI), computed from the same solves as the raw features;
    - their incorrect solves per core solver config;
    - their largest ``n_fevals_eff`` per core solver config, where ``n_fevals_eff`` is a solve's number of function
      evaluations, or `max_fevals` for an incorrect solve.

    An incorrect solve counts as `max_fevals` in `n_fevals_eff`, from which the solvers block is computed. The counts of
    incorrect solves therefore show how much each config's incorrect solves affect the features; the counts never
    reject a candidate.

    A candidate is rejected when 1 of its solves ends with `SolveStatus.FUNCTION_ERROR`, or when snuffled's diagnostics
    reject it at 1 of its analyses, by the rules of `extract_properties_or_rejection_reason`.
    """

    stage_id = PipelineStageId.CHARACTERIZATION

    def __init__(self, settings: CharacterizationSettings) -> None:
        """Create the stage, which solves and analyzes each candidate with the tuple sizes and budget of `settings`."""
        self.settings = settings

    @property
    def parameters(self) -> dict[str, int | str]:
        """Return the stage's settings, as `CharacterizationSettings.to_json_values` gives them."""
        return self.settings.to_json_values()

    def run(
        self,
        state_accessor: CharacterizationStateAccessor,
        *,
        worker_pool: WorkerPool,
        progress_tracker: PipelineProgressTracker,
    ) -> None:
        """Characterize the candidates, reject those whose solves or analyses fail, and store the results.

        The candidates are characterized in `CandidateCharacterizationTask` tasks on `worker_pool`.
        """
        # --- characterize, in the worker pool ---
        c_ranges = state_accessor.c_ranges()
        results_by_problem_id = self._run_in_formula_batches(
            list(c_ranges.items()),
            problem_id_key=lambda candidate: candidate[0],
            build_task=lambda batch: CandidateCharacterizationTask(
                candidates=batch, characterization_settings=self.settings
            ),
            worker_pool=worker_pool,
            progress_tracker=progress_tracker,
        )

        # --- rejections -------------------------
        kept_results: dict[ProblemId, CandidateCharacterizationResult] = {}
        for problem_id in c_ranges:
            result = results_by_problem_id[problem_id]
            if isinstance(result, str):
                state_accessor.reject(problem_id, result)
            else:
                kept_results[problem_id] = result

        # --- results of the kept candidates -----
        raw_feature_matrix = FeatureMatrix(
            problem_ids=tuple(kept_results),
            values=np.array([result.raw_features for result in kept_results.values()]).reshape(
                len(kept_results), len(DiversityFeatureFactory().feature_names)
            ),
        )
        state_accessor.set_characterization_results(
            CharacterizationResults(
                settings=self.settings,
                raw_feature_matrix=raw_feature_matrix,
                edis={problem_id: result.edi for problem_id, result in kept_results.items()},
                n_incorrect_solves_per_config={
                    problem_id: result.n_incorrect_solves_per_config for problem_id, result in kept_results.items()
                },
                max_resulting_n_fevals_eff_per_config={
                    problem_id: result.max_resulting_n_fevals_eff_per_config
                    for problem_id, result in kept_results.items()
                },
            )
        )
