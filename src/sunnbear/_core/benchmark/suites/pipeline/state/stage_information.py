"""The value objects of this module carry each pipeline stage's information to and from the stage's state accessor.

Each stage's state accessor takes and gives the stage's information in these objects and in plain mappings keyed by
`ProblemId`; a stage whose information has a type of its own in another package, such as `CRange` or `DifficultyTier`,
uses that type.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from typing import Any, NamedTuple, Self

import polars as pl

from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS
from sunnbear._core.benchmark.suites.pipeline.diversity_features import (
    CharacterizationSettings,
    DiversityFeatureFactory,
    FeatureMatrix,
    FeatureSubBlockScales,
)
from sunnbear._core.benchmark.suites.pipeline.selection import CandidatePool
from sunnbear._core.problems.core import ProblemId

# In a characterization's table of raw features, each config's column of incorrect solves is named with this prefix and
# the config's solver id.
_N_INCORRECT_SOLVES_PREFIX = "n_incorrect_solves_"
# In the same table, each config's column of its `max_resulting_n_fevals_eff_per_config` values is named with this
# prefix and the config's solver id.
_MAX_RESULTING_N_FEVALS_EFF_PREFIX = "max_resulting_n_fevals_eff_"
# In the same table, this column holds each candidate's empirical difficulty index (EDI).
_EDI_COLUMN_NAME = "edi"


# ==================================================================================================
#  IntervalBounds
# ==================================================================================================
class IntervalBounds(NamedTuple):
    """`IntervalBounds` holds a candidate's interval bounds ``a`` and ``b``, as candidate generation finds them."""

    a: float
    b: float


# ==================================================================================================
#  CharacterizationResults
# ==================================================================================================
@dataclass(frozen=True)
class CharacterizationResults:
    """`CharacterizationResults` holds what the characterization stage computed for the candidates that it keeps.

    Attributes:
        settings: The `CharacterizationSettings` of the stage's solves and analyses.
        raw_feature_matrix: The raw features of each kept candidate.
        edis: The empirical difficulty index (EDI) of each kept candidate, computed from the stage's solves.
        n_incorrect_solves_per_config: For each kept candidate, 1 count per core solver config, in the order of
            `solver_ids`: the number of that config's solves that gave no correct answer. Each config solves each
            candidate `settings.solver_mc_size` times.
        max_resulting_n_fevals_eff_per_config: For each kept candidate, 1 value per core solver config, in the order
            of `solver_ids`: the largest ``n_fevals_eff`` over that config's solves of the candidate. ``n_fevals_eff``
            is a solve's number of function evaluations, except that an incorrect solve counts as its full budget.

            - A value below the budget means that every solve was correct.
            - A value at the budget means that a solve was incorrect if the config's count in
              `n_incorrect_solves_per_config` is above 0, and that a correct solve used the full budget if that count
              is 0.
    """

    settings: CharacterizationSettings
    raw_feature_matrix: FeatureMatrix
    edis: Mapping[ProblemId, float]
    n_incorrect_solves_per_config: Mapping[ProblemId, tuple[int, ...]]
    max_resulting_n_fevals_eff_per_config: Mapping[ProblemId, tuple[int, ...]]

    @cached_property
    def sub_block_scales(self) -> FeatureSubBlockScales | None:
        """Return the feature and sub-block scales over the kept candidates; ``None`` if they are fewer than 2.

        Suite selection selects from these same candidates, so the scales are fitted on suite selection's own pool.
        """
        return DiversityFeatureFactory().fit_sub_block_scales(self.raw_feature_matrix)

    @property
    def solver_ids(self) -> tuple[str, ...]:
        """Return the ids of the core solver configs.

        The tuples of `n_incorrect_solves_per_config` and `max_resulting_n_fevals_eff_per_config` follow this order.
        """
        return DiversityFeatureFactory().solver_ids

    def build_scaled_feature_matrix(self, problem_ids: Sequence[ProblemId]) -> FeatureMatrix | None:
        """Return the scaled features of the candidates `problem_ids`; ``None`` when `sub_block_scales` is ``None``."""
        if self.sub_block_scales is None:
            return None
        else:
            return DiversityFeatureFactory().build_scaled_matrix(
                self.raw_feature_matrix.subset(problem_ids), self.sub_block_scales
            )

    def build_candidate_pool(self, problem_ids: Sequence[ProblemId]) -> CandidatePool:
        """Return the pool of the candidates `problem_ids`, with their scaled features and their EDIs.

        A candidate has the same scaled features in every pool, because `sub_block_scales` is computed from all
        candidates that characterization kept, not only from `problem_ids`.

        Raises:
            KeyError: If characterization did not keep 1 or more of `problem_ids`.
            ValueError: If `sub_block_scales` is ``None``, because characterization kept fewer than 2 candidates.
        """
        scaled_feature_matrix = self.build_scaled_feature_matrix(problem_ids)
        if scaled_feature_matrix is None:
            raise ValueError(
                "The candidate pool needs the scales of characterization, which stored none because it kept fewer than "
                "2 candidates."
            )
        else:
            # Every solve of characterization uses DEFAULT_N_BISECTION_FEVALS, so the EDIs belong to that value.
            return CandidatePool.from_feature_matrix(
                scaled_feature_matrix, edis=self.edis, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS
            )

    def to_raw_features_columns(self) -> dict[str, list[Any]]:
        """Return the results as table columns.

        The columns are:

        - ``problem_id``;
        - 1 per feature;
        - ``edi``;
        - 1 per config of `solver_ids`, with its counts of incorrect solves;
        - 1 per config of `solver_ids`, with its largest ``n_fevals_eff`` values.
        """
        problem_ids = self.raw_feature_matrix.problem_ids
        columns: dict[str, list[Any]] = {"problem_id": list(map(str, problem_ids))}
        for name, values in zip(DiversityFeatureFactory().feature_names, self.raw_feature_matrix.values.T, strict=True):
            columns[name] = values.tolist()
        columns[_EDI_COLUMN_NAME] = [self.edis[problem_id] for problem_id in problem_ids]
        for column_prefix, values_per_config in (
            (_N_INCORRECT_SOLVES_PREFIX, self.n_incorrect_solves_per_config),
            (_MAX_RESULTING_N_FEVALS_EFF_PREFIX, self.max_resulting_n_fevals_eff_per_config),
        ):
            for config_idx, solver_id in enumerate(self.solver_ids):
                columns[f"{column_prefix}{solver_id}"] = [
                    values_per_config[problem_id][config_idx] for problem_id in problem_ids
                ]
        return columns

    def incorrect_solves_table(self) -> pl.DataFrame:
        """Return, per core solver config, the number and fraction of incorrect solves over the kept candidates.

        The columns are ``solver_id``, ``n_solves``, ``n_incorrect_solves`` and ``incorrect_fraction``, which is null
        when the stage kept no candidate; the rows follow the order of `solver_ids`.
        """
        n_incorrect_solves = [
            sum(counts[config_idx] for counts in self.n_incorrect_solves_per_config.values())
            for config_idx in range(len(self.solver_ids))
        ]
        n_solves = len(self.raw_feature_matrix.problem_ids) * self.settings.solver_mc_size
        return pl.DataFrame(
            {
                "solver_id": list(self.solver_ids),
                "n_solves": [n_solves] * len(self.solver_ids),
                "n_incorrect_solves": n_incorrect_solves,
            },
            schema={"solver_id": pl.String(), "n_solves": pl.Int64(), "n_incorrect_solves": pl.Int64()},
        ).with_columns(
            incorrect_fraction=pl.when(pl.col("n_solves") > 0).then(pl.col("n_incorrect_solves") / pl.col("n_solves"))
        )

    def n_fevals_table(self) -> pl.DataFrame:
        """Return, per kept candidate and core solver config, the geometric mean and the largest ``n_fevals_eff``.

        The columns are:

        - ``problem_id`` and ``solver_id``;
        - ``geomean_n_fevals_eff``, the geometric mean of ``n_fevals_eff`` over the stage's Monte Carlo solves of the
          candidate; ``n_fevals_eff`` counts an incorrect solve as its full budget of function evaluations;
        - ``max_resulting_n_fevals_eff``, the largest ``n_fevals_eff`` over the same solves, as
          `max_resulting_n_fevals_eff_per_config` holds it.

        The rows follow the candidates' order, and within a candidate the order of `solver_ids`.
        """
        problem_ids = self.raw_feature_matrix.problem_ids
        solver_ids = self.solver_ids
        return pl.DataFrame(
            {
                "problem_id": [str(problem_id) for problem_id in problem_ids for _ in solver_ids],
                "solver_id": [solver_id for _ in problem_ids for solver_id in solver_ids],
                "geomean_n_fevals_eff": DiversityFeatureFactory()
                .geomean_columns(self.raw_feature_matrix)
                .ravel()
                .tolist(),
                "max_resulting_n_fevals_eff": [
                    max_resulting_n_fevals_eff
                    for problem_id in problem_ids
                    for max_resulting_n_fevals_eff in self.max_resulting_n_fevals_eff_per_config[problem_id]
                ],
            },
            schema={
                "problem_id": pl.String(),
                "solver_id": pl.String(),
                "geomean_n_fevals_eff": pl.Float64(),
                "max_resulting_n_fevals_eff": pl.Int32(),
            },
        )

    def to_json_values(self) -> dict[str, Any]:
        """Return the parts of the results that `to_raw_features_columns` leaves out, as JSON values."""
        return {"solver_ids": list(self.solver_ids), "settings": self.settings.to_json_values()}

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_raw_features_table(cls, table: pl.DataFrame, json_values: dict[str, Any]) -> Self:
        """Return the results that `table` and `json_values` hold.

        `table` holds the columns of `to_raw_features_columns`, and `json_values` the values of `to_json_values`.

        Raises:
            ValueError: If `json_values` records other solver ids than `DiversityFeatureFactory.solver_ids`, or `table`
                lacks a column of `to_raw_features_columns`, as for results that another sunnbear version wrote.
        """
        diversity_feature_factory = DiversityFeatureFactory()
        if tuple(json_values["solver_ids"]) != diversity_feature_factory.solver_ids:
            raise ValueError(
                f"The results were computed with the solver configs {json_values['solver_ids']}, not with "
                f"{list(diversity_feature_factory.solver_ids)}."
            )
        settings = CharacterizationSettings.from_json_values(json_values["settings"])
        problem_ids = [ProblemId.from_string(problem_id) for problem_id in table["problem_id"]]
        solver_ids = diversity_feature_factory.solver_ids
        n_incorrect_solves_columns = [f"{_N_INCORRECT_SOLVES_PREFIX}{solver_id}" for solver_id in solver_ids]
        max_resulting_n_fevals_eff_columns = [
            f"{_MAX_RESULTING_N_FEVALS_EFF_PREFIX}{solver_id}" for solver_id in solver_ids
        ]
        missing_columns = [
            column
            for column in (
                "problem_id",
                *diversity_feature_factory.feature_names,
                _EDI_COLUMN_NAME,
                *n_incorrect_solves_columns,
                *max_resulting_n_fevals_eff_columns,
            )
            if column not in table.columns
        ]
        if missing_columns:
            raise ValueError(f"The results lack the columns {missing_columns}.")
        n_incorrect_solves_per_config = table.select(n_incorrect_solves_columns).rows()
        max_resulting_n_fevals_eff_per_config = table.select(max_resulting_n_fevals_eff_columns).rows()
        return cls(
            settings=settings,
            raw_feature_matrix=FeatureMatrix(
                problem_ids=tuple(problem_ids),
                values=table.select(diversity_feature_factory.feature_names)
                .to_numpy()
                .reshape(len(problem_ids), len(diversity_feature_factory.feature_names)),
            ),
            edis=dict(zip(problem_ids, table[_EDI_COLUMN_NAME].to_list(), strict=True)),
            n_incorrect_solves_per_config=dict(zip(problem_ids, n_incorrect_solves_per_config, strict=True)),
            max_resulting_n_fevals_eff_per_config=dict(
                zip(problem_ids, max_resulting_n_fevals_eff_per_config, strict=True)
            ),
        )
