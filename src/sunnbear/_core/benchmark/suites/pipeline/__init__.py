"""This package holds the benchmark suite pipeline, the maintainer tooling that builds benchmark suites.

The pipeline is a sequence of stages that share 1 state. Every candidate stays in the state, and each stage adds its
information on the candidates that no stage before it dropped, and drops candidates of its own. The packages are:

- `core` holds the framework: what a stage is, its id, its manifest, and the workspace that stores the manifests;
- `snuffled_analysis` runs snuffled's analysis of a test problem, for every stage that needs one;
- `diversity_features` computes the candidates' diversity features and their empirical difficulty index (EDI);
- `selection` selects the pipeline's suites, each the most diverse candidates of its series, from the candidates'
  feature vectors and EDIs;
- `state` holds the state of a run, which each stage reaches only through its own state accessor;
- `stages` holds the stages, 1 module or subpackage per stage, whose names sort in run order;
- `BenchmarkSuitesBuildDetailsDeclaration` declares the build details of a run over the shipped test problems as a
  data artifact, which `load_benchmark_suites_build_details` loads as `BenchmarkSuitesBuildDetails`;
- `DETAILED_RESULTS_DECLARATION_PER_SERIES` declares, per series, the detailed results of its largest suite as a data
  artifact, and `load_benchmark_suites_detailed_results` loads them after checking that they come from the shipped
  build details' run;
- `run_pipeline` runs the stages in order on a set of formulas, sharing 1 pool of worker processes between them, at a
  `PipelineFidelity` that sets how much work the stages do.

This package also exports:

- the types that the methods of `BenchmarkSuitesBuildDetails` return;
- `CandidateValidationSettings`, the settings of candidate validation's checks;
- `CRangeCondition`, the condition that every value of ``c`` in a test problem's c-range must meet;
- `EndpointValueRatios`, the function's values at the interval's bounds for 1 value of ``c``, each divided by the
  value at the same bound for ``c = 0``, which `CRangeCondition` computes and checks.

Every run recomputes every stage. Maintainers run the pipeline from the command line, as `__main__` describes; it
writes its outputs to the workspace directory given there, outside the package.
"""

from .artifact import (
    DETAILED_RESULTS_DECLARATION_PER_SERIES,
    BenchmarkSuitesBuildDetailsDeclaration,
    load_benchmark_suites_build_details,
    load_benchmark_suites_detailed_results,
)
from .core import (
    PipelineStage,
    PipelineStageId,
    PipelineStageManifest,
    PipelineStop,
    PipelineStopError,
    PipelineWorkspace,
)
from .diversity_features import (
    SNUFFLED_PROPERTIES,
    SOLVERS_GPQ_LEVELS,
    CharacterizationSettings,
    DiversityFeatureFactory,
    FeatureBlock,
    FeatureMatrix,
    FeatureSubBlock,
    FeatureSubBlockScales,
)
from .fidelity import PipelineFidelity
from .runner import PipelineRunResult, run_pipeline, run_stages
from .selection import (
    DifficultyTier,
    EdiBinMapping,
    SuiteEdiBinInfo,
    SuiteSelectionDetails,
    SuiteSeparationInfo,
)
from .stages import (
    CandidateGenerationStage,
    CandidateValidationSettings,
    CandidateValidationStage,
    CharacterizationStage,
    CRangeCondition,
    EndpointValueRatios,
    SuiteDetailedResultsStage,
    SuiteSelectionStage,
)
from .state import (
    BenchmarkSuitesBuildDetails,
    CandidateDrop,
    CharacterizationResults,
    IntervalBounds,
    PipelineState,
)
