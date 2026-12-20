"""`PipelineStateStorage` holds the candidate registry and every stage's information of 1 pipeline run.

The storage converts its contents to files and back, as `PipelineStateStorage.to_files` describes.
"""

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, Self

import polars as pl

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuiteDetailedResults
from sunnbear._core.benchmark.suites.pipeline.core import PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.selection import DifficultyTier, EdiBinMapping, SuiteSelectionDetails
from sunnbear._core.problems.core import CRange, ProblemId
from sunnbear._core.utils.parquet import parquet_file_content

from .candidate_registry import CandidateRegistry
from .stage_information import CharacterizationResults, IntervalBounds

_TABLE_FILE_SUFFIX = ".parquet"
# This file holds the parts of the storage that are not tables, as `_json_contents` returns them.
_JSON_FILE_NAME = "storage.json"


# ==================================================================================================
#  PipelineStateStorage
# ==================================================================================================
@dataclass
class PipelineStateStorage:
    """`PipelineStateStorage` holds the registry of a run's candidates, and 1 structure per stage for its information.

    Only the state accessors write the storage. Each attribute below that holds information on candidates identifies
    those candidates by `ProblemId`; a stage's structure is ``None`` until its stage writes the structure.

    Attributes:
        candidate_registry: Every candidate, and the drop of each dropped one.
        interval_bounds: Candidate generation's interval bounds of each candidate.
        c_ranges: Validation's c-range of each valid candidate.
        characterization_results: Characterization's results on the candidates that it keeps.
        difficulty_tiers: Suite selection's difficulty tier of each candidate that it receives.
        edi_bin_mapping: Suite selection's `EdiBinMapping`, which gives the EDI bins of the run's suites.
        suite_selection_details: Suite selection's `SuiteSelectionDetails` of each suite that it selects, keyed by the
            suite's name, in the order that `SuiteSelectionStateAccessor.set_suite_selection_details` states.
        suite_detailed_results: The suite detailed results stage's `BenchmarkSuiteDetailedResults` of the largest suite
            of each series, keyed by the series' `series_id`.
    """

    candidate_registry: CandidateRegistry = field(default_factory=CandidateRegistry)
    interval_bounds: dict[ProblemId, IntervalBounds] | None = None
    c_ranges: dict[ProblemId, CRange] | None = None
    characterization_results: CharacterizationResults | None = None
    difficulty_tiers: dict[ProblemId, DifficultyTier] | None = None
    edi_bin_mapping: EdiBinMapping | None = None
    suite_selection_details: dict[str, SuiteSelectionDetails] | None = None
    suite_detailed_results: dict[str, BenchmarkSuiteDetailedResults] | None = None

    def unwritten_structure_names(self, stage_id: PipelineStageId) -> list[str]:
        """Return the names of the structures of the stage `stage_id` that the stage has not written yet."""
        is_written_by_name_per_stage: dict[PipelineStageId, dict[str, bool]] = {
            PipelineStageId.CANDIDATE_GENERATION: {"interval_bounds": self.interval_bounds is not None},
            PipelineStageId.CANDIDATE_VALIDATION: {"c_ranges": self.c_ranges is not None},
            PipelineStageId.CHARACTERIZATION: {"characterization_results": self.characterization_results is not None},
            PipelineStageId.SUITE_SELECTION: {
                "difficulty_tiers": self.difficulty_tiers is not None,
                "edi_bin_mapping": self.edi_bin_mapping is not None,
                "suite_selection_details": self.suite_selection_details is not None,
            },
            PipelineStageId.SUITE_DETAILED_RESULTS: {
                "suite_detailed_results": self.suite_detailed_results is not None,
            },
        }
        is_written_by_name = is_written_by_name_per_stage[stage_id]
        return [name for name, is_written in is_written_by_name.items() if not is_written]

    # --------------------------------------------------------------------------
    #  Files
    # --------------------------------------------------------------------------
    def to_files(self) -> dict[str, bytes]:
        """Return the storage's contents as files, each file name mapped to its content.

        `BenchmarkSuitesBuildDetails.to_files` describes the files, which are all its files except ``run.json``. The
        suite detailed results are not part of these files: each series' results are files of their own, those of
        `BenchmarkSuiteDetailedResults.to_files`.
        """
        tables = {"candidate_registry": self.candidate_registry.to_columns()}
        if self.interval_bounds is not None:
            tables["interval_bounds"] = self._columns_of(self.interval_bounds, "a", "b")
        if self.c_ranges is not None:
            tables["c_ranges"] = self._columns_of(self.c_ranges, "c_min", "c_max")
        if self.characterization_results is not None:
            tables["characterization_results"] = self.characterization_results.to_raw_features_columns()
        if self.difficulty_tiers is not None:
            tables["difficulty_tiers"] = {
                "problem_id": list(map(str, self.difficulty_tiers)),
                "difficulty_tier": [tier.value for tier in self.difficulty_tiers.values()],
            }
        files = {f"{name}{_TABLE_FILE_SUFFIX}": parquet_file_content(columns) for name, columns in tables.items()}
        files[_JSON_FILE_NAME] = (json.dumps(self._json_contents(), indent=2, sort_keys=True) + "\n").encode()
        return files

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _columns_of(information: dict[ProblemId, Any], *field_names: str) -> dict[str, list[Any]]:
        """Return `information` as table columns.

        The columns are ``problem_id``, and 1 per name in `field_names` with that field of each value.
        """
        return {
            "problem_id": list(map(str, information)),
            **{name: [getattr(value, name) for value in information.values()] for name in field_names},
        }

    def _json_contents(self) -> dict[str, Any]:
        """Return the structures that are not tables, and characterization's solver ids and settings, as JSON."""
        if self.characterization_results is not None:
            characterization_results = self.characterization_results.to_json_values()
        else:
            characterization_results = None
        if self.edi_bin_mapping is not None:
            edi_bin_mapping = self.edi_bin_mapping.to_json_values()
        else:
            edi_bin_mapping = None
        if self.suite_selection_details is not None:
            suite_selection_details = [details.to_json_values() for details in self.suite_selection_details.values()]
        else:
            suite_selection_details = None
        return {
            "characterization_results": characterization_results,
            "edi_bin_mapping": edi_bin_mapping,
            "suite_selection_details": suite_selection_details,
        }

    @staticmethod
    def _value_builders() -> dict[str, Callable[[dict[str, Any]], object]]:
        """Return the value builder of each structure with 1 value per candidate, except the characterization results.

        Each such structure is written as the table of its name; each value builder builds 1 value of the structure
        from 1 row of that table.
        """
        return {
            "interval_bounds": lambda row: IntervalBounds(a=row["a"], b=row["b"]),
            "c_ranges": lambda row: CRange(c_min=row["c_min"], c_max=row["c_max"]),
            "difficulty_tiers": lambda row: DifficultyTier(row["difficulty_tier"]),
        }

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_files(cls, files: Mapping[str, bytes]) -> Self:
        """Rebuild the storage from the output of `to_files`.

        Files without an EDI bin mapping give a storage without one.
        """
        json_contents = json.loads(files[_JSON_FILE_NAME])
        storage = cls(
            candidate_registry=CandidateRegistry.from_table(
                pl.read_parquet(files[f"candidate_registry{_TABLE_FILE_SUFFIX}"])
            )
        )
        if json_contents["characterization_results"] is not None:
            storage.characterization_results = CharacterizationResults.from_raw_features_table(
                pl.read_parquet(files[f"characterization_results{_TABLE_FILE_SUFFIX}"]),
                json_contents["characterization_results"],
            )
        # Each table of 1 row per candidate becomes the structure of the same name, 1 value per row.
        for name, build_value in cls._value_builders().items():
            table_file_name = f"{name}{_TABLE_FILE_SUFFIX}"
            if table_file_name in files:
                table = pl.read_parquet(files[table_file_name])
                problem_ids = [ProblemId.from_string(problem_id) for problem_id in table["problem_id"]]
                setattr(
                    storage, name, dict(zip(problem_ids, map(build_value, table.iter_rows(named=True)), strict=True))
                )
        if json_contents.get("edi_bin_mapping") is not None:
            storage.edi_bin_mapping = EdiBinMapping.from_json_values(json_contents["edi_bin_mapping"])
        if json_contents["suite_selection_details"] is not None:
            suite_selection_details = map(
                SuiteSelectionDetails.from_json_values, json_contents["suite_selection_details"]
            )
            storage.suite_selection_details = {
                details.benchmark_suite.name: details for details in suite_selection_details
            }
        return storage
