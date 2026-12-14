"""`PipelineFidelity` sets how much work the stages of the benchmark suite pipeline do."""

import argparse
from collections.abc import Mapping
from enum import Enum
from types import MappingProxyType

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize
from sunnbear._core.benchmark.suites.benchmark_suite import PUB_SERIES, SB_A_SERIES, SB_B_SERIES

from .diversity_features import CharacterizationSettings
from .snuffled_analysis import SnuffledAnalysisBudget

# `HIGH_DRAFT` characterizes as `HIGH` does, so both members share these settings.
_HIGH_CHARACTERIZATION_SETTINGS = CharacterizationSettings(
    solver_mc_size=MCTuplesSize.SIZE_1024,
    snuffled_mc_size=MCTuplesSize.SIZE_64,
    snuffled_budget=SnuffledAnalysisBudget.HIGH,
)


# ==================================================================================================
#  PipelineFidelity
# ==================================================================================================
class PipelineFidelity(Enum):
    """A `PipelineFidelity` sets how much work a run of the pipeline does, and so how long the run takes.

    Each member serves 1 kind of run:

    - `HIGH` builds the benchmark suites that a release ships as final, in a run of about a day;
    - `HIGH_DRAFT` uses `HIGH`'s characterization settings and 1/12 of `HIGH`'s hours of suite selection, so that a run
      of about half a day gives the same feature vectors as a `HIGH` run, but no final benchmark suites;
    - `MEDIUM` builds the benchmark suites in an overnight run, with fewer solves and snuffled analyses per candidate
      and a shorter suite selection than `HIGH`;
    - `LOW` takes a fraction of a `MEDIUM` run's time, so that a maintainer can rerun the pipeline often.

    Characterization's settings are calibrated for the time of a run over a catalog of about 100k valid test problems.
    Suite selection runs for the hours per series that each member sets, whatever the catalog's size: each
    `SuiteSelector` turns its series' hours into iteration counts.

    The members are listed by the time of a run over a catalog of about 100k valid test problems, longest first.
    Characterization takes most of a run's time, so no characterization setting of a member is higher than the same
    setting of the member listed before it. Between 2 members with the same characterization settings, the one with
    more hours of suite selection comes first; otherwise, the hours follow no such order.

    Each member sets the work of a whole run, so it does not map onto the member of `SnuffledAnalysisBudget` with the
    same name.

    A setting belongs to the fidelity only when it sets how much work a stage does. The selection rules, such as the
    objective of each `SuiteSelector`, are the same at every fidelity.

    Attributes:
        characterization_settings: The `CharacterizationSettings` of `CharacterizationStage`.
        selection_hours_per_series_id: The hours of suite selection of each series, keyed by its `series_id`, as its
            selector class's `SearchTimeEstimator` models them on the maintainer's machine; on another machine, a run
            takes as many iterations and a different time. The pub-series gets a tenth of the other series' hours,
            because its pools are small, so a tenth of the hours still gives its searches many iterations per
            candidate.
    """

    HIGH = (
        _HIGH_CHARACTERIZATION_SETTINGS,
        MappingProxyType({SB_A_SERIES.series_id: 6.0, SB_B_SERIES.series_id: 6.0, PUB_SERIES.series_id: 0.6}),
    )
    HIGH_DRAFT = (
        _HIGH_CHARACTERIZATION_SETTINGS,
        MappingProxyType({SB_A_SERIES.series_id: 0.5, SB_B_SERIES.series_id: 0.5, PUB_SERIES.series_id: 0.05}),
    )
    MEDIUM = (
        CharacterizationSettings(
            solver_mc_size=MCTuplesSize.SIZE_256,
            snuffled_mc_size=MCTuplesSize.SIZE_16,
            snuffled_budget=SnuffledAnalysisBudget.HIGH,
        ),
        MappingProxyType({SB_A_SERIES.series_id: 2.0, SB_B_SERIES.series_id: 2.0, PUB_SERIES.series_id: 0.2}),
    )
    LOW = (
        CharacterizationSettings(
            solver_mc_size=MCTuplesSize.SIZE_64,
            snuffled_mc_size=MCTuplesSize.SIZE_16,
            snuffled_budget=SnuffledAnalysisBudget.LOW,
        ),
        MappingProxyType({SB_A_SERIES.series_id: 0.25, SB_B_SERIES.series_id: 0.25, PUB_SERIES.series_id: 0.025}),
    )

    def __init__(
        self, characterization_settings: CharacterizationSettings, selection_hours_per_series_id: Mapping[str, float]
    ) -> None:
        """Store the parts of the member's value as the fidelity's attributes."""
        self.characterization_settings = characterization_settings
        self.selection_hours_per_series_id = selection_hours_per_series_id

    @property
    def cli_name(self) -> str:
        """Return the fidelity's name on the command line: the member's name in lower case."""
        return self.name.lower()

    @classmethod
    def add_cli_argument(cls, parser: argparse.ArgumentParser) -> None:
        """Add the ``--fidelity`` argument to `parser`; `from_cli_name` turns its value into a fidelity."""
        parser.add_argument(
            "--fidelity",
            type=str.lower,
            choices=[fidelity.cli_name for fidelity in cls],
            default=cls.LOW.cli_name,
            help="how much work the stages do (default: %(default)s)",
        )

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_cli_name(cls, cli_name: str) -> "PipelineFidelity":
        """Return the fidelity whose `cli_name` is `cli_name`."""
        return cls[cli_name.upper()]
