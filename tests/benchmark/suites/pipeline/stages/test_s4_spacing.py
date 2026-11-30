"""`SpacingStage` drops near-duplicate candidates of each formula, in each difficulty tier on its own:

- it partitions the candidates by the tier of their coarse EDI, and spaces each tier without regard to the others;
- per formula and tier, its pass goes through the candidates in ascending order of their coarse EDI, always keeps the
  first and the last, and keeps each candidate in between that lies at least the tier's minimum distance from every
  kept one;
- per tier, it finds by bisection a minimum distance at which it keeps at least the tier's target number of
  candidates and keeps fewer at some distance at most a fraction `SPACING_MIN_DISTANCE_RTOL` above that minimum
  distance; when it keeps fewer than the target at the lower end of `SPACING_MIN_DISTANCE_RANGE`, or at least the
  target at its upper end, it takes that end; a tier without a target takes the lower end;
- it stores each tier's minimum distance, and each dropped candidate's nearest kept candidate;
- `from_tier_counts` multiplies each tier's count by `pool_size_ratio`.

The tests give the stage its scaled coarse features directly, not those that the state computes. With
`DEFAULT_N_BISECTION_FEVALS` (40), an EDI below 10 is tier A, from 10 to 20 tier B, from 20 to 40 tier C, and from 40
on tier D.
"""

import numpy as np
import pytest

from sunnbear._core.benchmark.suites.pipeline.core import PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.diversity_features import FeatureMatrix
from sunnbear._core.benchmark.suites.pipeline.selection import DifficultyTier
from sunnbear._core.benchmark.suites.pipeline.stages import (
    DEFAULT_SPACING_POOL_SIZE_RATIO,
    SPACING_MIN_DISTANCE_RANGE,
    SPACING_MIN_DISTANCE_RTOL,
    SpacingStage,
    s4_spacing,
)
from sunnbear._core.benchmark.suites.pipeline.state import CandidateDrop, NearestKeptCandidate, SpacingStateAccessor
from sunnbear._core.problems.core import ProblemId
from sunnbear._core.utils.worker_pool import WorkerPool
from tests.benchmark.suites.pipeline.example_states import build_state_before, record_calls

_IN_PROCESS_WORKER_POOL = WorkerPool(n_workers=1)
_NEAR_DUPLICATE = CandidateDrop(stage_id=PipelineStageId.SPACING, reason="near_duplicate", is_rejection=False)


def _run_spacing(
    candidates: dict[str, tuple[float, tuple[float, ...]]] | None,
    monkeypatch: pytest.MonkeyPatch,
    *,
    target_n_kept_candidates_per_tier: dict[DifficultyTier, int],
    problem_ids: list[str] | None = None,
) -> tuple[dict[ProblemId, CandidateDrop | None], dict[ProblemId, NearestKeptCandidate], dict[DifficultyTier, float]]:
    """Run spacing on `candidates`; return each candidate's drop, the stored nearest kept candidates and the stored
    minimum distance of each tier.

    `candidates` maps each problem id to the candidate's coarse EDI and scaled feature vector. When `candidates` is
    ``None``, coarse characterization has no scales, and the candidates are `problem_ids`.
    """
    if candidates is not None:
        problem_ids = list(candidates)
        scaled_feature_matrix = FeatureMatrix(
            problem_ids=tuple(map(ProblemId.from_string, problem_ids)),
            values=np.array([vector for _, vector in candidates.values()]),
        )
        edis = {ProblemId.from_string(problem_id): edi for problem_id, (edi, _) in candidates.items()}
    else:
        scaled_feature_matrix = None
        edis = None
    monkeypatch.setattr(SpacingStateAccessor, "coarse_scaled_feature_matrix", lambda self: scaled_feature_matrix)
    nearest_kept_candidates_calls = record_calls(monkeypatch, SpacingStateAccessor, "set_nearest_kept_candidates")
    min_distance_calls = record_calls(monkeypatch, SpacingStateAccessor, "set_spacing_min_distances")
    state = build_state_before(PipelineStageId.SPACING, [ProblemId.from_string(p) for p in problem_ids], edis=edis)

    state.run_stage(SpacingStage(target_n_kept_candidates_per_tier), worker_pool=_IN_PROCESS_WORKER_POOL)

    [(nearest_kept_candidates,)], [(min_distances,)] = nearest_kept_candidates_calls, min_distance_calls
    drops = {ProblemId.from_string(p): state.drop_of(ProblemId.from_string(p)) for p in problem_ids}
    return drops, dict(nearest_kept_candidates), dict(min_distances)


def test_the_pass_goes_in_edi_order_and_keeps_the_candidates_far_enough_from_every_kept_one(monkeypatch):
    """At a minimum distance of 1, formula f99.1 keeps p=2 and p=3, its candidates with the lowest and the highest EDI,
    and p=4, which lies at least 1 from both. It drops p=1, closer than 1 to p=2, and p=5, closer than 1 to p=3.

    Formula f99.2's only candidate is kept, although it coincides with a kept candidate of f99.1."""
    # --- arrange ----------------------
    monkeypatch.setattr(s4_spacing, "SPACING_MIN_DISTANCE_RANGE", (1.0, 1.0))

    # --- act --------------------------
    drops, nearest_kept_candidates, _ = _run_spacing(
        {
            "f99.1[p=1]": (24.0, (0.6, 0.0)),  # p=1 lies at 0.6 from p=2
            "f99.1[p=2]": (22.0, (0.0, 0.0)),  # p=2 has the lowest EDI
            "f99.1[p=3]": (30.0, (3.0, 0.0)),  # p=3 has the highest EDI
            "f99.1[p=4]": (26.0, (1.2, 0.0)),  # p=4 lies at 1.2 from p=2 and at 1.8 from p=3
            "f99.1[p=5]": (28.0, (2.5, 0.0)),  # p=5 lies at 0.5 from p=3
            "f99.2": (22.0, (0.0, 0.0)),
        },
        monkeypatch,
        target_n_kept_candidates_per_tier={DifficultyTier.C: 1},
    )

    # --- assert -----------------------
    dropped_problem_ids = [problem_id for problem_id, drop in drops.items() if drop is not None]
    assert [str(problem_id) for problem_id in dropped_problem_ids] == ["f99.1[p=1]", "f99.1[p=5]"]
    assert all(drops[problem_id] == _NEAR_DUPLICATE for problem_id in dropped_problem_ids)
    assert {str(p): (str(n.problem_id), n.distance) for p, n in nearest_kept_candidates.items()} == {
        "f99.1[p=1]": ("f99.1[p=2]", pytest.approx(0.6)),
        "f99.1[p=5]": ("f99.1[p=3]", pytest.approx(0.5)),
    }


def test_the_first_and_the_last_candidate_are_kept_whatever_their_distance(monkeypatch):
    """Candidates with equal EDIs keep the order of candidate generation, so p=1 and p=3 are f99.1's first and last
    candidate: the stage keeps both, although they lie closer together than the minimum distance of 1, and drops p=2.
    Formula f99.2 keeps both of its 2 identical candidates."""
    # --- arrange ----------------------
    monkeypatch.setattr(s4_spacing, "SPACING_MIN_DISTANCE_RANGE", (1.0, 1.0))

    # --- act --------------------------
    drops, nearest_kept_candidates, _ = _run_spacing(
        {
            "f99.1[p=1]": (25.0, (0.0, 0.0)),
            "f99.1[p=2]": (25.0, (0.3, 0.0)),  # p=2 lies at 0.3 from p=1 and at 0.1 from p=3
            "f99.1[p=3]": (25.0, (0.2, 0.0)),
            "f99.2[p=1]": (25.0, (0.0, 0.0)),
            "f99.2[p=2]": (25.0, (0.0, 0.0)),
        },
        monkeypatch,
        target_n_kept_candidates_per_tier={DifficultyTier.C: 1},
    )

    # --- assert -----------------------
    assert [str(problem_id) for problem_id, drop in drops.items() if drop is not None] == ["f99.1[p=2]"]
    assert {str(p): (str(n.problem_id), n.distance) for p, n in nearest_kept_candidates.items()} == {
        "f99.1[p=2]": ("f99.1[p=3]", pytest.approx(0.1))
    }


# Formula f99.1 has 4 candidates of tier C on a line at 0, 0.05, 0.5 and 5, in the order of their EDIs, so the stage
# keeps 4 of them at a minimum distance up to 0.05, 3 up to 0.5, and 2 above 0.5.
_CANDIDATES_ON_A_LINE = {
    "f99.1[p=1]": (22.0, (0.0, 0.0)),
    "f99.1[p=2]": (24.0, (0.05, 0.0)),
    "f99.1[p=3]": (26.0, (0.5, 0.0)),
    "f99.1[p=4]": (28.0, (5.0, 0.0)),
}


@pytest.mark.parametrize(
    "target_n_kept_candidates, min_distance_at_crossing, n_kept_expected",
    [
        pytest.param(3, 0.5, 3, id="the_number_kept_falls_below_3_above_0.5"),
        pytest.param(4, 0.05, 4, id="the_number_kept_falls_below_4_above_0.05"),
    ],
)
def test_the_stage_finds_by_bisection_the_min_distance_at_which_the_number_kept_crosses_the_target(
    monkeypatch, target_n_kept_candidates: int, min_distance_at_crossing: float, n_kept_expected: int
):
    """On `_CANDIDATES_ON_A_LINE`, the stage keeps exactly the target number of candidates, at a minimum distance at
    most a fraction `SPACING_MIN_DISTANCE_RTOL` below the largest distance at which it keeps that number."""
    # --- act --------------------------
    drops, _, min_distances = _run_spacing(
        _CANDIDATES_ON_A_LINE,
        monkeypatch,
        target_n_kept_candidates_per_tier={DifficultyTier.C: target_n_kept_candidates},
    )

    # --- assert -----------------------
    assert min_distance_at_crossing / (1.0 + SPACING_MIN_DISTANCE_RTOL) < min_distances[DifficultyTier.C]
    assert min_distances[DifficultyTier.C] <= min_distance_at_crossing
    assert list(drops.values()).count(None) == n_kept_expected


@pytest.mark.parametrize(
    "target_n_kept_candidates, min_distance_expected, n_kept_expected",
    [
        pytest.param(2, SPACING_MIN_DISTANCE_RANGE[1], 2, id="the_upper_end_reaches_the_target"),
        pytest.param(5, SPACING_MIN_DISTANCE_RANGE[0], 4, id="the_lower_end_does_not_reach_the_target"),
    ],
)
def test_the_stage_takes_an_end_of_the_range_where_the_number_kept_does_not_cross_the_target_inside_it(
    monkeypatch, target_n_kept_candidates: int, min_distance_expected: float, n_kept_expected: int
):
    """On `_CANDIDATES_ON_A_LINE`, the stage takes the upper end of `SPACING_MIN_DISTANCE_RANGE` for a target of 2,
    because it keeps at least 2 candidates at every distance, and the lower end for a target of 5, because it keeps
    fewer than 5 at every distance."""
    # --- act --------------------------
    drops, _, min_distances = _run_spacing(
        _CANDIDATES_ON_A_LINE,
        monkeypatch,
        target_n_kept_candidates_per_tier={DifficultyTier.C: target_n_kept_candidates},
    )

    # --- assert -----------------------
    assert min_distances[DifficultyTier.C] == min_distance_expected
    assert list(drops.values()).count(None) == n_kept_expected


def test_without_scales_every_candidate_is_kept(monkeypatch):
    """Coarse characterization has no scales when it keeps fewer than 2 candidates; the stage then keeps every
    candidate, stores no nearest kept candidate, and stores the lower end of `SPACING_MIN_DISTANCE_RANGE` as the minimum
    distance of every tier."""
    # --- act --------------------------
    drops, nearest_kept_candidates, min_distances = _run_spacing(
        None, monkeypatch, target_n_kept_candidates_per_tier={DifficultyTier.A: 1}, problem_ids=["f99.1"]
    )

    # --- assert -----------------------
    assert drops == {ProblemId.from_string("f99.1"): None}
    assert nearest_kept_candidates == {}
    assert min_distances == dict.fromkeys(DifficultyTier, SPACING_MIN_DISTANCE_RANGE[0])


def test_each_tier_is_spaced_on_its_own(monkeypatch):
    """Formula f99.1 has 3 candidates of tier A and 3 of tier C at the same 3 points. At a minimum distance of 1, each
    tier keeps its first and its last candidate and drops the one in between, whose nearest kept candidate is of its
    own tier: the stage compares no candidate with a candidate of another tier."""
    # --- arrange ----------------------
    monkeypatch.setattr(s4_spacing, "SPACING_MIN_DISTANCE_RANGE", (1.0, 1.0))

    # --- act --------------------------
    drops, nearest_kept_candidates, _ = _run_spacing(
        {
            "f99.1[p=1]": (2.0, (0.0, 0.0)),
            "f99.1[p=2]": (4.0, (0.1, 0.0)),
            "f99.1[p=3]": (6.0, (0.3, 0.0)),
            "f99.1[p=4]": (22.0, (0.0, 0.0)),
            "f99.1[p=5]": (24.0, (0.1, 0.0)),
            "f99.1[p=6]": (26.0, (0.3, 0.0)),
        },
        monkeypatch,
        target_n_kept_candidates_per_tier={DifficultyTier.A: 1, DifficultyTier.C: 1},
    )

    # --- assert -----------------------
    assert [str(problem_id) for problem_id, drop in drops.items() if drop is not None] == ["f99.1[p=2]", "f99.1[p=5]"]
    assert {str(p): (str(n.problem_id), n.distance) for p, n in nearest_kept_candidates.items()} == {
        "f99.1[p=2]": ("f99.1[p=1]", pytest.approx(0.1)),
        "f99.1[p=5]": ("f99.1[p=4]", pytest.approx(0.1)),
    }


def test_each_tier_gets_its_own_min_distance_and_a_tier_without_a_target_takes_the_lower_end(monkeypatch):
    """Tier C holds `_CANDIDATES_ON_A_LINE` with a target of 3, so it keeps 3 at a minimum distance up to 0.5; tier A
    holds the same 4 points of formula f99.2 without a target, so it keeps all 4 at the lower end of
    `SPACING_MIN_DISTANCE_RANGE`. Tier B has a target but no candidates, and tier D has neither a target nor candidates:
    both take the lower end."""
    # --- arrange ----------------------
    candidates = {
        **_CANDIDATES_ON_A_LINE,
        **{
            problem_id.replace("f99.1", "f99.2"): (edi - 20.0, vector)
            for problem_id, (edi, vector) in _CANDIDATES_ON_A_LINE.items()
        },
    }

    # --- act --------------------------
    drops, _, min_distances = _run_spacing(
        candidates,
        monkeypatch,
        target_n_kept_candidates_per_tier={DifficultyTier.B: 5, DifficultyTier.C: 3},
    )

    # --- assert -----------------------
    assert 0.5 / (1.0 + SPACING_MIN_DISTANCE_RTOL) < min_distances[DifficultyTier.C] <= 0.5
    lower_end = SPACING_MIN_DISTANCE_RANGE[0]
    assert {
        tier: min_distances[tier] for tier in (DifficultyTier.A, DifficultyTier.B, DifficultyTier.D)
    } == dict.fromkeys((DifficultyTier.A, DifficultyTier.B, DifficultyTier.D), lower_end)
    assert sum(drop is None for problem_id, drop in drops.items() if problem_id.formula_id == "f99.1") == 3
    assert sum(drop is None for problem_id, drop in drops.items() if problem_id.formula_id == "f99.2") == 4


def test_the_stage_from_tier_counts_scales_each_count_by_the_ratio():
    """`from_tier_counts` multiplies each tier's count by `pool_size_ratio`, by default
    `DEFAULT_SPACING_POOL_SIZE_RATIO`, and leaves out a tier without a count."""
    # --- act --------------------------
    stage_with_default = SpacingStage.from_tier_counts({DifficultyTier.A: 2, DifficultyTier.C: 3})
    stage_with_ratio = SpacingStage.from_tier_counts({DifficultyTier.A: 2}, pool_size_ratio=5)

    # --- assert -----------------------
    assert stage_with_default.target_n_kept_candidates_per_tier == {
        DifficultyTier.A: 2 * DEFAULT_SPACING_POOL_SIZE_RATIO,
        DifficultyTier.C: 3 * DEFAULT_SPACING_POOL_SIZE_RATIO,
    }
    assert stage_with_ratio.target_n_kept_candidates_per_tier == {DifficultyTier.A: 10}
