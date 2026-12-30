"""`BenchmarkSuitesBuildDetails` holds a read-only copy of the outcome of 1 run of the benchmark suite pipeline.

`PipelineState.create_build_details` builds the build details, which hold:

- every candidate;
- what each stage that finished found about each candidate;
- which stage dropped each dropped candidate, and why;
- the stage that stopped the run early, if any, and why.

Each consumer builds what it needs from the read methods, which return:

- each finished stage's information, most of it keyed by `ProblemId`;
- each dropped candidate's `CandidateDrop`: the stage that dropped it, and why;
- the distance between 2 test problems in the objective of the a-series and the b-series;
- tables that:

  - count the drops and the incorrect solves;
  - list the rejections per formula;
  - count each suite's test problems per difficulty tier and its EDI bins without a candidate and without a test
    problem;
  - give each suite's diversities and how its test problems spread over formulas.

The build details convert themselves to files and back, and say whether they still fit the installed sunnbear's test
problems.
"""

import copy
import dataclasses
import json
from collections import Counter
from collections.abc import Mapping
from typing import Self

import polars as pl

from sunnbear._core.benchmark.suites.pipeline.core import PipelineStageId, PipelineStop
from sunnbear._core.benchmark.suites.pipeline.selection import (
    DifficultyTier,
    EdiBinMapping,
    SuiteSelectionDetails,
    SunnbearSuiteSelector,
)
from sunnbear._core.problems.core import CRange, FormulaRegistry, ProblemId
from sunnbear._core.utils.module_imports import worker_pool_for_modules

from .candidate_registry import CandidateDrop
from .interval_bounds_per_candidate import build_interval_bounds_per_candidate
from .stage_information import CharacterizationResults, IntervalBounds
from .storage import PipelineStateStorage

_RUN_FILE_NAME = "run.json"


# ==================================================================================================
#  BenchmarkSuitesBuildDetails
# ==================================================================================================
class BenchmarkSuitesBuildDetails:
    """`BenchmarkSuitesBuildDetails` holds every candidate of a run, and the information of each stage that finished.

    The build details are read-only: they copy the run's information when they are created, and each read method
    returns a copy or an immutable value. A stage that stopped the run did not finish, so its information is not part of
    the build details.

    Attributes:
        finished_stage_ids: The stages that ran to their end, in run order.
        stop: The stage that stopped the run, and why; ``None`` when every stage of the run finished.
    """

    def __init__(
        self,
        *,
        storage: PipelineStateStorage,
        finished_stage_ids: tuple[PipelineStageId, ...],
        stop: PipelineStop | None,
    ) -> None:
        """Create the build details of a run whose information `storage` holds, which the build details copy."""
        self._storage = copy.deepcopy(storage)
        self.finished_stage_ids = finished_stage_ids
        self.stop = stop

    # --------------------------------------------------------------------------
    #  Candidates and drops
    # --------------------------------------------------------------------------
    @property
    def problem_ids(self) -> tuple[ProblemId, ...]:
        """Return the ids of every candidate, dropped or not, in the order of candidate generation."""
        return self._storage.candidate_registry.problem_ids

    @property
    def remaining_problem_ids(self) -> tuple[ProblemId, ...]:
        """Return the ids of the candidates that no stage dropped, in the order of candidate generation."""
        return self._storage.candidate_registry.remaining_problem_ids

    def drop_of(self, problem_id: ProblemId) -> CandidateDrop | None:
        """Return the `CandidateDrop` of the candidate `problem_id`, or ``None`` if no stage dropped it.

        Raises:
            KeyError: If `problem_id` is not a candidate of the run.
        """
        return self._storage.candidate_registry.drop_of(problem_id)

    # --------------------------------------------------------------------------
    #  Each finished stage's information, or None for a stage that did not finish
    # --------------------------------------------------------------------------
    def interval_bounds(self) -> dict[ProblemId, IntervalBounds] | None:
        """Return candidate generation's interval bounds of each candidate.

        Return ``None`` when candidate generation did not finish.
        """
        return self._copy_if_finished(PipelineStageId.CANDIDATE_GENERATION, self._storage.interval_bounds)

    def c_ranges(self) -> dict[ProblemId, CRange] | None:
        """Return validation's c-range of each valid candidate.

        Return ``None`` when validation did not finish.
        """
        return self._copy_if_finished(PipelineStageId.CANDIDATE_VALIDATION, self._storage.c_ranges)

    def characterization_results(self) -> CharacterizationResults | None:
        """Return characterization's results on the candidates that it kept.

        Return ``None`` when characterization did not finish.
        """
        return self._copy_if_finished(PipelineStageId.CHARACTERIZATION, self._storage.characterization_results)

    def edis(self) -> dict[ProblemId, float] | None:
        """Return the empirical difficulty index (EDI) of each candidate that characterization kept.

        Return ``None`` when characterization did not finish.
        """
        results = self.characterization_results()
        if results is None:
            return None
        else:
            return dict(results.edis)

    def difficulty_tiers(self) -> dict[ProblemId, DifficultyTier] | None:
        """Return suite selection's difficulty tier of each candidate that suite selection received.

        Return ``None`` when suite selection did not finish.
        """
        return self._copy_if_finished(PipelineStageId.SUITE_SELECTION, self._storage.difficulty_tiers)

    def edi_bin_mapping(self) -> EdiBinMapping | None:
        """Return suite selection's `EdiBinMapping`, which gives the EDI bins of the suites, for every suite size.

        Return ``None`` when suite selection did not finish, or when the build details hold no mapping.
        """
        return self._copy_if_finished(PipelineStageId.SUITE_SELECTION, self._storage.edi_bin_mapping)

    def suite_selection_details(self) -> dict[str, SuiteSelectionDetails] | None:
        """Return suite selection's `SuiteSelectionDetails` of each suite, keyed by the suite's name.

        The suites follow the order that `SuiteSelectionStateAccessor.set_suite_selection_details` states. Return
        ``None`` when suite selection did not finish.
        """
        return self._copy_if_finished(PipelineStageId.SUITE_SELECTION, self._storage.suite_selection_details)

    # --------------------------------------------------------------------------
    #  Distance between 2 test problems
    # --------------------------------------------------------------------------
    def compute_suite_selection_distance(self, problem_id: ProblemId, other_problem_id: ProblemId) -> float:
        """Return the distance between 2 test problems in the objective of the a-series and the b-series.

        Both series select test problems that lie far apart under this distance; the pub-series does not use it.

        `SunnbearSuiteSelector.distance_cls` defines the distance, which depends on the formulas of the 2 test problems
        and on their features, divided by scales. Each build computes these scales from its own candidates, so 2 builds
        can give different distances for the same 2 test problems.

        Raises:
            KeyError: If characterization did not keep 1 or both of the test problems, for example because validation
                rejected 1 of them.
            ValueError: If characterization did not finish, or kept fewer than 2 candidates, so that the build has no
                scales for the features.
        """
        results = self._storage.characterization_results
        if PipelineStageId.CHARACTERIZATION not in self.finished_stage_ids or results is None:
            raise ValueError("The distance needs the results of characterization, which did not finish.")
        else:
            distances = SunnbearSuiteSelector.compute_distances(
                results.build_candidate_pool([problem_id]), results.build_candidate_pool([other_problem_id])
            )
            return float(distances[0, 0])

    # --------------------------------------------------------------------------
    #  Tables
    # --------------------------------------------------------------------------
    def drop_counts(self) -> pl.DataFrame:
        """Return 1 row per formula, stage and reason of a drop, with the number of candidates dropped.

        The columns are ``formula_id``, ``stage_id``, ``reason``, ``is_rejection`` and ``n_dropped``; the rows follow
        the run order of the stages, and within a stage the order of each formula's first drop.
        """
        counts = Counter(
            (problem_id.formula_id, drop.stage_id, drop.reason, drop.is_rejection)
            for problem_id in self.problem_ids
            if (drop := self.drop_of(problem_id)) is not None
        )
        stage_order = list(PipelineStageId)
        rows = sorted(counts.items(), key=lambda item: stage_order.index(item[0][1]))
        return pl.DataFrame(
            [
                {
                    "formula_id": formula_id,
                    "stage_id": stage_id.value,
                    "reason": reason,
                    "is_rejection": is_rejection,
                    "n_dropped": n_dropped,
                }
                for (formula_id, stage_id, reason, is_rejection), n_dropped in rows
            ],
            schema={
                "formula_id": pl.String(),
                "stage_id": pl.String(),
                "reason": pl.String(),
                "is_rejection": pl.Boolean(),
                "n_dropped": pl.Int64(),
            },
        )

    def candidate_counts(self, stage_id: PipelineStageId) -> pl.DataFrame:
        """Return 1 row per formula whose candidates reached the stage `stage_id`, and how many of them it kept.

        The columns are:

        - ``formula_id``;
        - ``n_candidates``, the number of the formula's candidates that no stage before `stage_id` dropped;
        - ``n_kept``, the number of those candidates that `stage_id` did not drop either.

        The rows follow the order of candidate generation.
        """
        stage_position = list(PipelineStageId).index(stage_id)
        n_candidates: Counter[str] = Counter()
        n_kept: Counter[str] = Counter()
        for problem_id in self.problem_ids:
            drop = self.drop_of(problem_id)
            if drop is not None:
                drop_position = list(PipelineStageId).index(drop.stage_id)
            else:
                drop_position = len(PipelineStageId)
            if drop_position >= stage_position:
                n_candidates[problem_id.formula_id] += 1
                n_kept[problem_id.formula_id] += int(drop_position > stage_position)
        return pl.DataFrame(
            {
                "formula_id": list(n_candidates),
                "n_candidates": list(n_candidates.values()),
                "n_kept": [n_kept[formula_id] for formula_id in n_candidates],
            },
            schema={"formula_id": pl.String(), "n_candidates": pl.Int64(), "n_kept": pl.Int64()},
        )

    def rejections_per_formula(self, stage_id: PipelineStageId) -> list[tuple[str, int, int, dict[str, int]]]:
        """Return the rejections of the stage `stage_id`, per formula with candidates that the stage rejected.

        Each item holds the formula id, the formula's numbers of candidates and of kept candidates, as in
        `candidate_counts`, and its number of rejections per reason. The items follow the order of candidate generation.
        """
        rejections = self.drop_counts().filter((pl.col("stage_id") == stage_id.value) & pl.col("is_rejection"))
        rejected_formula_ids = set(rejections["formula_id"])
        return [
            (
                row["formula_id"],
                row["n_candidates"],
                row["n_kept"],
                dict(rejections.filter(pl.col("formula_id") == row["formula_id"]).select("reason", "n_dropped").rows()),
            )
            for row in self.candidate_counts(stage_id).iter_rows(named=True)
            if row["formula_id"] in rejected_formula_ids
        ]

    def incorrect_solves_table(self) -> pl.DataFrame | None:
        """Return the number and fraction of incorrect solves of each core solver config in characterization.

        The columns are those of `CharacterizationResults.incorrect_solves_table`. Return ``None`` when characterization
        did not finish.
        """
        results = self.characterization_results()
        if results is None:
            return None
        else:
            return results.incorrect_solves_table()

    def n_fevals_table(self) -> pl.DataFrame | None:
        """Return each core solver config's geometric mean and largest ``n_fevals_eff`` per kept candidate.

        The columns are those of `CharacterizationResults.n_fevals_table`. Return ``None`` when characterization did not
        finish.
        """
        results = self.characterization_results()
        if results is None:
            return None
        else:
            return results.n_fevals_table()

    def suite_tier_counts(self) -> pl.DataFrame | None:
        """Return 1 row per selected suite, with its number of test problems per difficulty tier.

        The rows follow the order of `suite_selection_details`. The columns are:

        - ``suite_name``, ``series_id`` and ``size``;
        - 1 column ``n_candidates_<tier>`` per `DifficultyTier`, with the tier's value in lower case;
        - ``diversity``, the diversity score of the suite's own test problems.

        Return ``None`` when suite selection did not finish.
        """
        suite_selection_details = self.suite_selection_details()
        difficulty_tiers = self.difficulty_tiers()
        if suite_selection_details is None or difficulty_tiers is None:
            return None
        else:
            rows = []
            for selection_details in suite_selection_details.values():
                suite = selection_details.benchmark_suite
                tier_counts = Counter(difficulty_tiers[problem_id] for problem_id in suite.problem_ids)
                rows.append(
                    {
                        "suite_name": suite.name,
                        "series_id": suite.series_id,
                        "size": len(suite.problem_ids),
                        **{f"n_candidates_{tier.value.lower()}": tier_counts[tier] for tier in DifficultyTier},
                        "diversity": selection_details.diversity,
                    }
                )
            return pl.DataFrame(rows)

    def suite_edi_bin_counts_per_tier(self) -> pl.DataFrame | None:
        """Return 1 row per suite and tier, counting its bins without a candidate and those without a test problem.

        The rows follow the order of `suite_selection_details`, and within a suite the order of `DifficultyTier`; a
        suite that was selected without bins has no row. The columns are:

        - ``suite_name`` and ``series_id``;
        - ``difficulty_tier``, the tier's value;
        - ``n_bins``, the tier's number of bins in the suite;
        - ``n_bins_without_candidate``, the number of those bins in which the suite's pool held no candidate;
        - ``n_bins_without_test_problem``, the number of those bins in which the suite holds no test problem.

        Return ``None`` when suite selection did not finish.
        """
        suite_selection_details = self.suite_selection_details()
        if suite_selection_details is None:
            return None
        else:
            rows = []
            for selection_details in suite_selection_details.values():
                edi_bin_info = selection_details.edi_bin_info
                if edi_bin_info is not None:
                    n_bins_without_candidate_per_tier = edi_bin_info.count_bins_without_candidate_per_tier()
                    n_bins_without_test_problem_per_tier = edi_bin_info.count_bins_without_test_problem_per_tier()
                    rows += [
                        {
                            "suite_name": selection_details.benchmark_suite.name,
                            "series_id": selection_details.benchmark_suite.series_id,
                            "difficulty_tier": tier.value,
                            "n_bins": edi_bin_info.n_bins_per_tier,
                            "n_bins_without_candidate": n_bins_without_candidate_per_tier[tier],
                            "n_bins_without_test_problem": n_bins_without_test_problem_per_tier[tier],
                        }
                        for tier in DifficultyTier
                    ]
            return pl.DataFrame(
                rows,
                schema={
                    "suite_name": pl.String(),
                    "series_id": pl.String(),
                    "difficulty_tier": pl.String(),
                    "n_bins": pl.Int64(),
                    "n_bins_without_candidate": pl.Int64(),
                    "n_bins_without_test_problem": pl.Int64(),
                },
            )

    def suite_diversities_and_formula_counts(self) -> pl.DataFrame | None:
        """Return 1 row per suite, with its diversities and how its test problems spread over formulas.

        The rows follow the order of `suite_selection_details`; a suite without separations has no row. The columns
        are:

        - ``suite_name`` and ``series_id``;
        - ``l1_diversity`` and ``formula_scaled_l1_diversity``, the 2 diversities of the suite's `SuiteSeparationInfo`;
        - ``distance_to_a_series_suite``, the suite's distance to the a-series suite of the same size, which is null for
          a suite outside the b-series;
        - ``n_formulas``, the number of formulas among the suite's test problems;
        - ``max_n_test_problems_per_formula``, the largest number of the suite's test problems that share 1 formula.

        Return ``None`` when suite selection did not finish.
        """
        suite_selection_details = self.suite_selection_details()
        if suite_selection_details is None:
            return None
        else:
            rows = []
            for selection_details in suite_selection_details.values():
                separation_info = selection_details.separation_info
                if separation_info is not None:
                    suite = selection_details.benchmark_suite
                    formula_counts = Counter(problem_id.formula_number for problem_id in suite.problem_ids)
                    rows.append(
                        {
                            "suite_name": suite.name,
                            "series_id": suite.series_id,
                            "l1_diversity": separation_info.l1_diversity,
                            "formula_scaled_l1_diversity": separation_info.formula_scaled_l1_diversity,
                            "distance_to_a_series_suite": selection_details.distance_to_a_series_suite,
                            "n_formulas": len(formula_counts),
                            "max_n_test_problems_per_formula": max(formula_counts.values()),
                        }
                    )
            return pl.DataFrame(
                rows,
                schema={
                    "suite_name": pl.String(),
                    "series_id": pl.String(),
                    "l1_diversity": pl.Float64(),
                    "formula_scaled_l1_diversity": pl.Float64(),
                    "distance_to_a_series_suite": pl.Float64(),
                    "n_formulas": pl.Int64(),
                    "max_n_test_problems_per_formula": pl.Int64(),
                },
            )

    # --------------------------------------------------------------------------
    #  Files
    # --------------------------------------------------------------------------
    def to_files(self) -> dict[str, bytes]:
        """Return the build details as files, each file name mapped to its content.

        The files are the format of the artifact `benchmark_suites_build_details`:

        - ``run.json`` holds the ids of the finished stages, and the stage that stopped the run and why, or ``null``
          when no stage stopped it;
        - ``storage.json`` holds the information that is not per candidate: characterization's settings and solver ids,
          suite selection's `EdiBinMapping`, and the `SuiteSelectionDetails` of each suite;
        - each structure of `PipelineStateStorage` that holds information per candidate is 1 Parquet table, named after
          the structure, with 1 row per candidate that the structure covers and the candidate's id in the column
          ``problem_id``. The table ``candidate_registry`` holds every candidate, with the stage and reason of its drop
          and whether the drop is a rejection, which are null for a candidate that no stage dropped;
        - characterization's results are the Parquet table ``characterization_results``, with 1 column per name of
          `DiversityFeatureFactory.feature_names`, the column ``edi`` with the stage's EDIs, and 2 columns per core
          solver config: ``n_incorrect_solves_<solver id>`` and ``max_resulting_n_fevals_eff_<solver id>``.

        The suite detailed results stage writes no file here: `PipelineState.suite_detailed_results_per_series` gives
        each series' `BenchmarkSuiteDetailedResults`, whose `to_files` returns that series' own files.

        A structure that its stage has not written has no file. The files also hold what a stage that stopped
        the run wrote before it stopped; the read methods of build details rebuilt from these files still return
        ``None`` for that stage.
        """
        if self.stop is not None:
            stop = dataclasses.asdict(self.stop)
        else:
            stop = None
        run_contents = {"finished_stage_ids": list(self.finished_stage_ids), "stop": stop}
        return self._storage.to_files() | {
            _RUN_FILE_NAME: (json.dumps(run_contents, indent=2, sort_keys=True) + "\n").encode()
        }

    # --------------------------------------------------------------------------
    #  Staleness
    # --------------------------------------------------------------------------
    def staleness_reasons(self) -> list[str]:
        """Return why the build details no longer fit the installed sunnbear's test problems; empty when they fit.

        The build details fit when their candidates are exactly the candidates of the registered formulas, so that a
        consumer finds each of these candidates, and no other, in `FormulaRegistry`. `from_files` checks the build
        details' other references to the installed sunnbear, such as their core solver configs and stage ids, when it
        reads them back.

        The method builds the registered candidates, which takes a minute or more, in 1 worker process per logical CPU.
        Each worker process runs the main script again, so a script that calls this method does so under
        ``if __name__ == "__main__":``.
        """
        formulas = FormulaRegistry.formulas()
        module_names = {type(formula).__module__ for formula in formulas}
        with worker_pool_for_modules(n_workers=None, module_names=module_names) as worker_pool:
            registered_problem_ids = set(build_interval_bounds_per_candidate(formulas, worker_pool=worker_pool))
        problem_ids = set(self._storage.candidate_registry.problem_ids)
        unregistered_problem_ids = sorted(map(str, problem_ids - registered_problem_ids))
        missing_problem_ids = sorted(map(str, registered_problem_ids - problem_ids))
        reasons = []
        if unregistered_problem_ids:
            reasons.append(
                f"{len(unregistered_problem_ids)} candidates are not registered, e.g. {unregistered_problem_ids[0]}"
            )
        if missing_problem_ids:
            reasons.append(
                f"{len(missing_problem_ids)} registered candidates are missing, e.g. {missing_problem_ids[0]}"
            )
        return reasons

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _copy_if_finished[T](self, stage_id: PipelineStageId, information: T) -> T | None:
        """Return a copy of `information` if the stage `stage_id` finished, else ``None``."""
        if stage_id in self.finished_stage_ids:
            return copy.deepcopy(information)
        else:
            return None

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_files(cls, files: Mapping[str, bytes]) -> Self:
        """Rebuild the build details from the output of `to_files`.

        Raises:
            ValueError: If the characterization results lack a column, or record core solver configs other than
                `DiversityFeatureFactory.solver_ids`, or the files hold a stage id or a `DifficultyTier` value that
                this sunnbear does not define.
            KeyError: If `files` lacks a file or a field of the `to_files` output.
        """
        run_contents = json.loads(files[_RUN_FILE_NAME])
        if run_contents["stop"] is not None:
            stop = PipelineStop(
                stage_id=PipelineStageId(run_contents["stop"]["stage_id"]), reason=run_contents["stop"]["reason"]
            )
        else:
            stop = None
        return cls(
            storage=PipelineStateStorage.from_files(files),
            finished_stage_ids=tuple(PipelineStageId(stage_id) for stage_id in run_contents["finished_stage_ids"]),
            stop=stop,
        )
