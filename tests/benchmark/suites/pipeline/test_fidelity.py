"""`PipelineFidelity` lists `HIGH`, `MEDIUM` and `LOW`; no setting of a member is higher than the same setting of the
member listed before it, and each member gives hours to every built-in series."""

from itertools import pairwise

from sunnbear._core.benchmark.suites.benchmark_suite import BUILT_IN_SERIES
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity
from sunnbear._core.benchmark.suites.pipeline.snuffled_analysis import SnuffledAnalysisBudget


def test_no_setting_increases_along_the_listed_members():
    """The members are listed as `HIGH`, `MEDIUM`, `LOW`, and no setting increases from each member to the next, with
    the snuffled budget compared by each of its sample counts."""
    # --- arrange / act ----------------
    setting_values_per_fidelity = [
        (
            fidelity.characterization_settings.solver_mc_size,
            fidelity.characterization_settings.snuffled_mc_size,
            *fidelity.characterization_settings.snuffled_budget.value,
            *(fidelity.selection_hours_per_series_id[series.series_id] for series in BUILT_IN_SERIES),
        )
        for fidelity in PipelineFidelity
    ]

    # --- assert -----------------------
    assert list(PipelineFidelity) == [PipelineFidelity.HIGH, PipelineFidelity.MEDIUM, PipelineFidelity.LOW]
    for earlier_values, later_values in pairwise(setting_values_per_fidelity):
        assert all(earlier >= later for earlier, later in zip(earlier_values, later_values, strict=True))


def test_each_fidelity_uses_its_own_characterization_budget():
    """Each `CHARACTERIZATION_` member of `SnuffledAnalysisBudget` is the budget of exactly 1 fidelity."""
    # --- arrange / act ----------------
    used_budget_names = [fidelity.characterization_settings.snuffled_budget.name for fidelity in PipelineFidelity]

    # --- assert -----------------------
    assert sorted(used_budget_names) == sorted(
        budget.name for budget in SnuffledAnalysisBudget if budget.name.startswith("CHARACTERIZATION_")
    )


def test_each_fidelity_gives_hours_to_exactly_the_built_in_series():
    """The hours of suite selection of each fidelity are keyed by the `series_id` of each built-in series, and of no
    other series."""
    # --- act / assert -----------------
    for fidelity in PipelineFidelity:
        assert set(fidelity.selection_hours_per_series_id) == {series.series_id for series in BUILT_IN_SERIES}


def test_the_suite_detailed_results_solve_as_often_as_characterization():
    """Each fidelity's number of solves of the suite detailed results stage is characterization's number of solves."""
    # --- act / assert -----------------
    for fidelity in PipelineFidelity:
        assert fidelity.suite_detailed_results_mc_size == fidelity.characterization_settings.solver_mc_size
