"""`SpacingStage`, the fourth stage of the benchmark suite pipeline, drops near-duplicate candidates of each formula.

Dense parameter grids give candidates of 1 formula whose feature vectors lie close together. Such candidates raise the
cost of fine characterization and add little to the diversity of the benchmark suites, so the stage keeps, per formula
and difficulty tier, only candidates that lie at least a minimum distance apart.

The stage spaces each difficulty tier on its own, because suite selection requires each suite to hold a share of test
problems of each tier, and so needs enough candidates of each tier. Per tier, it searches by bisection for a minimum
distance at which it keeps at least the tier's target number of candidates.

A tier with fewer candidates than its target gets the lower end of `SPACING_MIN_DISTANCE_RANGE` as its minimum distance,
so it loses only its near duplicates, and a scarce tier keeps a larger share of its candidates than a plentiful one.
"""

import math
from collections.abc import Mapping
from typing import TYPE_CHECKING, Self

import numpy as np

from sunnbear._core.benchmark.suites.pipeline.core import PipelineStage, PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.selection import DifficultyTier
from sunnbear._core.benchmark.suites.pipeline.state import NearestKeptCandidate, SpacingStateAccessor
from sunnbear._core.stats import l1_distances_to
from sunnbear._core.utils.worker_pool import WorkerPool

if TYPE_CHECKING:
    from sunnbear._core.problems.core import ProblemId

# `SpacingStage` searches for its minimum distance between these 2 ends.
#
# A distance is measured in multiples of the mean pairwise L1 distance within a block of the coarse feature vectors, so
# the range runs from 1/1000 of the mean distance, at which only nearly identical candidates are dropped, to 10 times
# the mean distance.
SPACING_MIN_DISTANCE_RANGE = (1e-3, 10.0)
# `SpacingStage`'s search narrows an interval of distances, which starts as `SPACING_MIN_DISTANCE_RANGE`; the search
# stops once the interval's upper end lies at most this fraction above its lower end. The tolerance is on the distance,
# not on the number of kept candidates, because that number can jump between 2 nearby distances.
SPACING_MIN_DISTANCE_RTOL = 1e-6

# A tier's target number of kept candidates is this many times the number of test problems of that tier that the
# largest benchmark suite must hold, so the ratio sets the size of the candidate pool from which suite selection
# selects. Fine characterization and suite selection run on every candidate that spacing keeps, and fine
# characterization takes far longer per candidate than coarse characterization, so the ratio also sets the cost of the
# stages after spacing.
DEFAULT_SPACING_POOL_SIZE_RATIO = 16


# ==================================================================================================
#  SpacingStage
# ==================================================================================================
class SpacingStage(PipelineStage[SpacingStateAccessor]):
    """`SpacingStage` keeps, per formula and tier, candidates that lie at least a minimum distance apart.

    The stage partitions the candidates by their coarse tier, the `DifficultyTier` of their empirical difficulty index
    (EDI) from coarse characterization, and spaces each tier on its own:

    - **the minimum distance:** per tier, the stage finds it by bisection within `SPACING_MIN_DISTANCE_RANGE`. At that
      distance the stage keeps, over all formulas together, at least the tier's target number of candidates of that
      tier, and it keeps fewer at a distance at most a fraction `SPACING_MIN_DISTANCE_RTOL` above that distance.
      `_choose_min_distance` describes the search, and what it returns when the number of kept candidates does not
      reach the target inside the range;
    - **a tier without a target** gets the lower end of `SPACING_MIN_DISTANCE_RANGE` as its minimum distance, so it
      loses only its near duplicates.

    The stage stores the minimum distance of each tier.

    The distance between 2 candidates is the L1 distance between their coarse feature vectors, with each block divided
    by its scale, as `SpacingStateAccessor.coarse_scaled_feature_matrix` gives them. Each block then has a mean pairwise
    distance of 1, so a minimum distance is measured in multiples of a block's mean pairwise distance.

    Per formula and tier, a pass runs over the candidates in ascending order of their coarse EDI; candidates with equal
    EDIs keep the order of candidate generation, so the result is deterministic. The pass:

    - keeps the first and the last candidate in that order, whatever the minimum distance, so that a formula keeps its
      easiest and its hardest candidate of each tier, and a formula with 2 or more candidates in a tier keeps at least
      2 of them;
    - then keeps each candidate in between whose distance to every kept candidate, including the last candidate in
      that order, is at least the tier's minimum distance.

    The stage drops each other candidate as a near duplicate, which is valid but not kept, and stores, for each dropped
    candidate, the nearest kept candidate of the same formula and tier.

    When coarse characterization kept fewer than 2
    candidates, it has no block scales; the stage then keeps every candidate, and stores the lower end of
    `SPACING_MIN_DISTANCE_RANGE` as the minimum distance of every tier.

    The stage runs in the main process, not in the run's worker pool: per formula it compares a few feature vectors, and
    each worker would have to import the formulas' modules only to receive the candidates.
    """

    stage_id = PipelineStageId.SPACING

    def __init__(self, target_n_kept_candidates_per_tier: Mapping[DifficultyTier, int]) -> None:
        """Create the stage, which aims to keep at least each tier's target number of candidates.

        `target_n_kept_candidates_per_tier` maps a tier to its target; a tier that the mapping leaves out loses only its
        near duplicates.
        """
        self.target_n_kept_candidates_per_tier = dict(target_n_kept_candidates_per_tier)

    @property
    def parameters(self) -> dict[str, int]:
        """Return the target number of kept candidates of each tier that has one, as 1 parameter per tier.

        A manifest records only scalar parameter values.
        """
        return {
            f"target_n_kept_candidates_{tier.value.lower()}": self.target_n_kept_candidates_per_tier[tier]
            for tier in DifficultyTier
            if tier in self.target_n_kept_candidates_per_tier
        }

    def run(self, state_accessor: SpacingStateAccessor, *, worker_pool: WorkerPool) -> None:
        """Choose each tier's minimum distance, drop the near duplicates, and store the stage's information.

        The information is the minimum distance of each tier and the nearest kept candidate of each dropped candidate.
        The stage does not use `worker_pool`.
        """
        # --- candidates per tier and formula ----
        scaled_feature_matrix = state_accessor.coarse_scaled_feature_matrix()
        problem_ids_per_tier_and_formula: dict[tuple[DifficultyTier, str], list[ProblemId]] = {}
        vectors_per_tier_and_formula: dict[tuple[DifficultyTier, str], np.ndarray] = {}
        if scaled_feature_matrix is not None:
            edis = state_accessor.coarse_edis()
            tiers = state_accessor.coarse_difficulty_tiers()
            for problem_id in scaled_feature_matrix.problem_ids:
                tier_and_formula = (tiers[problem_id], problem_id.formula_id)
                problem_ids_per_tier_and_formula.setdefault(tier_and_formula, []).append(problem_id)
            for tier_and_formula, problem_ids in problem_ids_per_tier_and_formula.items():
                # The sort is stable, so candidates with equal EDIs keep the order of candidate generation.
                problem_ids.sort(key=edis.__getitem__)
                vectors_per_tier_and_formula[tier_and_formula] = scaled_feature_matrix.subset(problem_ids).values

        # --- minimum distance per tier ----------
        min_distances = {
            tier: self._choose_min_distance(
                [
                    vectors
                    for (vectors_tier, _), vectors in vectors_per_tier_and_formula.items()
                    if vectors_tier is tier
                ],
                target_n_kept_candidates=self.target_n_kept_candidates_per_tier.get(tier),
            )
            for tier in DifficultyTier
        }
        state_accessor.set_spacing_min_distances(min_distances)

        # --- spacing, per tier and formula ------
        nearest_kept_candidates: dict[ProblemId, NearestKeptCandidate] = {}
        for (tier, formula_id), problem_ids in problem_ids_per_tier_and_formula.items():
            vectors = vectors_per_tier_and_formula[tier, formula_id]
            kept_positions = self._select_kept_positions(vectors, min_distances[tier])
            for position, problem_id in enumerate(problem_ids):
                if position not in kept_positions:
                    distances_to_kept = l1_distances_to(vectors[kept_positions], vectors[position])
                    nearest_idx = int(np.argmin(distances_to_kept))
                    nearest_kept_candidates[problem_id] = NearestKeptCandidate(
                        problem_id=problem_ids[kept_positions[nearest_idx]],
                        distance=float(distances_to_kept[nearest_idx]),
                    )
                    state_accessor.drop(problem_id, "near_duplicate")
        state_accessor.set_nearest_kept_candidates(nearest_kept_candidates)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @classmethod
    def _choose_min_distance(
        cls, vectors_per_formula: list[np.ndarray], *, target_n_kept_candidates: int | None
    ) -> float:
        """Return a minimum distance at which the formulas together keep at least `target_n_kept_candidates`.

        `vectors_per_formula` holds 1 array per formula: the scaled feature vectors of the formula's candidates of 1
        tier, 1 per row, in ascending order of their EDI. Without a target, return the lower end of
        `SPACING_MIN_DISTANCE_RANGE`. Otherwise the search narrows an interval of distances, which starts as
        `SPACING_MIN_DISTANCE_RANGE`:

        - **each step:** take the geometric mean of the interval's 2 ends; when the formulas keep at least the target
          there, it becomes the interval's lower end, and otherwise its upper end;
        - **the stop:** once the interval's upper end lies at most a fraction `SPACING_MIN_DISTANCE_RTOL` above its
          lower end, return the lower end, at which the formulas keep at least the target. The number of steps depends
          only on the range and the tolerance;
        - **at the ends of the range:** when the formulas keep fewer candidates than the target at the lower end,
          return the lower end before any step; when they keep at least the target at the upper end, return the upper
          end.

        The number of kept candidates need not fall with each larger distance: the pass keeps a candidate by its
        distance to the candidates kept before it, and those change with the minimum distance.

        The search therefore finds a distance at which the formulas keep at least the target and keep fewer just above
        it, not necessarily the largest such distance.
        """
        lower, upper = SPACING_MIN_DISTANCE_RANGE
        if target_n_kept_candidates is None:  # noqa: SIM114 (no target and too few candidates are separate cases)
            return lower
        elif cls._count_kept_candidates(vectors_per_formula, lower) < target_n_kept_candidates:
            return lower
        elif cls._count_kept_candidates(vectors_per_formula, upper) >= target_n_kept_candidates:
            return upper
        else:
            while upper > lower * (1.0 + SPACING_MIN_DISTANCE_RTOL):
                # the geometric mean of the 2 ends is the midpoint of their logarithms
                geometric_mean = math.sqrt(lower * upper)
                if cls._count_kept_candidates(vectors_per_formula, geometric_mean) >= target_n_kept_candidates:
                    lower = geometric_mean
                else:
                    upper = geometric_mean
            return lower

    @classmethod
    def _count_kept_candidates(cls, vectors_per_formula: list[np.ndarray], min_distance: float) -> int:
        """Return how many candidates the formulas together keep at `min_distance`."""
        return sum(len(cls._select_kept_positions(vectors, min_distance)) for vectors in vectors_per_formula)

    @staticmethod
    def _select_kept_positions(vectors: np.ndarray, min_distance: float) -> list[int]:
        """Return, in ascending order, the positions in `vectors` of the kept candidates at `min_distance`.

        `vectors` holds the scaled feature vectors of 1 formula's candidates of 1 tier, 1 per row, in the order of the
        pass: ascending EDI.
        """
        last_position = len(vectors) - 1
        # A formula with 1 candidate has the same first and last position.
        kept_positions = sorted({0, last_position})
        for position in range(1, last_position):
            distances_to_kept = l1_distances_to(vectors[kept_positions], vectors[position])
            if distances_to_kept.min() >= min_distance:
                kept_positions.append(position)
        return sorted(kept_positions)

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_tier_counts(
        cls, tier_counts: Mapping[DifficultyTier, int], *, pool_size_ratio: int = DEFAULT_SPACING_POOL_SIZE_RATIO
    ) -> Self:
        """Return the stage whose target of each tier is `pool_size_ratio` times the tier's count in `tier_counts`.

        `tier_counts` holds, per tier, the number of test problems of that tier that the largest benchmark suite must
        hold, as `SuiteSelectionStage.largest_suite_tier_counts` returns it.
        """
        return cls({tier: pool_size_ratio * count for tier, count in tier_counts.items()})
