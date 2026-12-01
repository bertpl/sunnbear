"""This module re-exports the shipped benchmark suites' build details and the types that their read methods return.

- `load_benchmark_suites_build_details()` returns the build details as `BenchmarkSuitesBuildDetails`: what the benchmark
  suite pipeline decided for each candidate test problem, stage by stage, with `PipelineStageId` naming the stages;
- a dropped candidate has a `CandidateDrop`, a valid one its `IntervalBounds` and its c-range;
- characterization gives each candidate a feature vector and an empirical difficulty index (EDI), held in
  `CharacterizationResults` with the `CharacterizationSettings` that produced them; `DiversityFeatureFactory` computes
  the features, whose blocks `FeatureBlock` names and whose snuffled properties `SNUFFLED_PROPERTIES` lists;
- each candidate's EDI puts it in a `DifficultyTier`, and suite selection records, per benchmark suite, its
  `SuiteSelectionDetails` with a `QuotaFulfillment` per quota.

How the pipeline builds the benchmark suites is described in the docstring of the implementation package,
`sunnbear._core.benchmark.suites.pipeline`.
"""

from sunnbear._core.benchmark.suites.pipeline import (
    SNUFFLED_PROPERTIES,
    BenchmarkSuitesBuildDetails,
    CandidateDrop,
    CharacterizationResults,
    CharacterizationSettings,
    DifficultyTier,
    DiversityFeatureFactory,
    FeatureBlock,
    FeatureBlockScales,
    FeatureMatrix,
    IntervalBounds,
    PipelineStageId,
    QuotaFulfillment,
    SuiteSelectionDetails,
    load_benchmark_suites_build_details,
)

__all__ = [
    "SNUFFLED_PROPERTIES",
    "BenchmarkSuitesBuildDetails",
    "CandidateDrop",
    "CharacterizationResults",
    "CharacterizationSettings",
    "DifficultyTier",
    "DiversityFeatureFactory",
    "FeatureBlock",
    "FeatureBlockScales",
    "FeatureMatrix",
    "IntervalBounds",
    "PipelineStageId",
    "QuotaFulfillment",
    "SuiteSelectionDetails",
    "load_benchmark_suites_build_details",
]
