"""`SuiteSelectionDetails` records how suite selection selected 1 benchmark suite."""

from dataclasses import dataclass
from typing import Any, Self

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuite

from .suite_edi_bin_info import SuiteEdiBinInfo
from .suite_separation_info import SuiteSeparationInfo


# ==================================================================================================
#  SuiteSelectionDetails
# ==================================================================================================
@dataclass(frozen=True)
class SuiteSelectionDetails:
    """`SuiteSelectionDetails` records how suite selection selected 1 suite.

    These details are part of the build details of a pipeline run; a user of the suite needs only its `BenchmarkSuite`.

    Attributes:
        benchmark_suite: The selected suite.
        diversity: The diversity score of the suite's own test problems by the objective of its series, as the series'
            `SuiteSelector.compute_diversity_score` computes it. The series have different objectives, so the scores
            of 2 series do not compare.
        edi_bin_info: The suite's EDI bins, with its test problems per bin; ``None`` for a suite that was selected
            without bins.
        separation_info: The suite's separations and diversities; ``None`` for a suite whose details were written
            without them.
        distance_to_a_series_suite: For a suite of the b-series, the geometric mean, over its test problems, of each
            one's formula-scaled L1 distance to the nearest test problem of the a-series suite of the same size;
            ``None`` for any other suite.
    """

    benchmark_suite: BenchmarkSuite
    diversity: float
    edi_bin_info: SuiteEdiBinInfo | None = None
    separation_info: SuiteSeparationInfo | None = None
    distance_to_a_series_suite: float | None = None

    def to_json_values(self) -> dict[str, Any]:
        """Return the details as JSON values, 1 key per attribute."""
        if self.edi_bin_info is not None:
            edi_bin_info = self.edi_bin_info.to_json_values()
        else:
            edi_bin_info = None
        if self.separation_info is not None:
            separation_info = self.separation_info.to_json_values()
        else:
            separation_info = None
        return {
            "benchmark_suite": self.benchmark_suite.to_json_values(),
            "diversity": self.diversity,
            "edi_bin_info": edi_bin_info,
            "separation_info": separation_info,
            "distance_to_a_series_suite": self.distance_to_a_series_suite,
        }

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_json_values(cls, json_values: dict[str, Any]) -> Self:
        """Return the details that the output of `to_json_values` holds.

        JSON values without the key ``edi_bin_info``, ``separation_info`` or ``distance_to_a_series_suite`` give
        details without the bins, the separations or that distance.
        """
        separation_info_values = json_values.get("separation_info")
        if separation_info_values is not None:
            separation_info = SuiteSeparationInfo.from_json_values(separation_info_values)
        else:
            separation_info = None
        edi_bin_info_values = json_values.get("edi_bin_info")
        if edi_bin_info_values is not None:
            edi_bin_info = SuiteEdiBinInfo.from_json_values(edi_bin_info_values)
        else:
            edi_bin_info = None
        return cls(
            benchmark_suite=BenchmarkSuite.from_json_values(json_values["benchmark_suite"]),
            diversity=json_values["diversity"],
            edi_bin_info=edi_bin_info,
            separation_info=separation_info,
            distance_to_a_series_suite=json_values.get("distance_to_a_series_suite"),
        )
