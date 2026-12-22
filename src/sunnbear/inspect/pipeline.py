"""This module re-exports `BenchmarkSuitesBuildDetails`, its loader, and the types that its methods return.

- `load_benchmark_suites_build_details()` returns the build details as `BenchmarkSuitesBuildDetails`: what the benchmark
  suite pipeline decided for each candidate test problem, stage by stage, with `PipelineStageId` naming the stages;
- a dropped candidate has a `CandidateDrop`, which records the stage that dropped it and why, and a valid candidate
  has its `IntervalBounds` and its c-range, the range of its parameter `c`;
- `CandidateValidationSettings` holds the settings of candidate validation's checks, such as the largest
  bound-to-width ratio ``max(abs(a), abs(b)) / (b - a)`` of a valid interval;
- characterization gives each candidate a feature vector and an empirical difficulty index (EDI), held in
  `CharacterizationResults` with the `CharacterizationSettings` that produced them; the feature vectors form a
  `FeatureMatrix`, 1 row per candidate; a `FeatureBlock` is the part of a feature vector that comes from 1 source,
  and `FeatureSubBlockScales` holds the scale of each feature and of each `FeatureSubBlock`, a group of features of the
  scaled feature vector; the sub-blocks of a block add equal parts to the block's mean pairwise L1 distance;
- `CharacterizationResults` also holds, per candidate, each core solver config's number of incorrect solves and
  largest number of function evaluations, where an incorrect solve counts as its full budget;
- `DiversityFeatureFactory` computes the features and names them;
- `SOLVERS_GPQ_LEVELS` lists the quantile levels of the geometric pseudo-quantile (gpq) features;
- `SNUFFLED_PROPERTIES` lists the root and function properties of the snuffled package that the features use;
- `BenchmarkSuitesBuildDetails.compute_suite_selection_distance` gives the distance between 2 test problems, as the
  selection of the benchmark suites of the a-series and the b-series uses it;
- each candidate's EDI puts it in a `DifficultyTier`; for each benchmark suite, suite selection records a
  `SuiteSelectionDetails`;
- a benchmark suite of the a-series or the b-series holds 1 test problem per EDI bin: the build's `EdiBinMapping` gives
  the bins' bounds for every suite size, and each suite's `SuiteEdiBinInfo` holds the candidates and test problems
  per bin, and its merged bins: groups of neighboring bins that share 1 quota where the suite's candidates are too few
  to give each bin its own test problem;
- each suite's `SuiteSeparationInfo` holds the suite's diversities under the L1 distance and the formula-scaled L1
  distance, and the distance of each of its test problems to the nearest other one, which shows which of its
  test problems lie close to another one.

How the pipeline builds the benchmark suites is described in the docstring of the implementation package,
`sunnbear._core.benchmark.suites.pipeline`.
"""

from sunnbear._core.benchmark.suites.pipeline import (
    SNUFFLED_PROPERTIES,
    SOLVERS_GPQ_LEVELS,
    BenchmarkSuitesBuildDetails,
    CandidateDrop,
    CandidateValidationSettings,
    CharacterizationResults,
    CharacterizationSettings,
    DifficultyTier,
    DiversityFeatureFactory,
    EdiBinMapping,
    FeatureBlock,
    FeatureMatrix,
    FeatureSubBlock,
    FeatureSubBlockScales,
    IntervalBounds,
    PipelineStageId,
    SuiteEdiBinInfo,
    SuiteSelectionDetails,
    SuiteSeparationInfo,
    load_benchmark_suites_build_details,
)

__all__ = [
    "SNUFFLED_PROPERTIES",
    "SOLVERS_GPQ_LEVELS",
    "BenchmarkSuitesBuildDetails",
    "CandidateDrop",
    "CandidateValidationSettings",
    "CharacterizationResults",
    "CharacterizationSettings",
    "DifficultyTier",
    "DiversityFeatureFactory",
    "EdiBinMapping",
    "FeatureBlock",
    "FeatureMatrix",
    "FeatureSubBlock",
    "FeatureSubBlockScales",
    "IntervalBounds",
    "PipelineStageId",
    "SuiteEdiBinInfo",
    "SuiteSelectionDetails",
    "SuiteSeparationInfo",
    "load_benchmark_suites_build_details",
]
