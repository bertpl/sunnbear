"""`SuiteSelectionDetails` records how suite selection selected 1 benchmark suite."""

from dataclasses import asdict, dataclass
from typing import Any, Self

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuite

from .quota_fulfillment import QuotaFulfillment


# ==================================================================================================
#  SuiteSelectionDetails
# ==================================================================================================
@dataclass(frozen=True)
class SuiteSelectionDetails:
    """`SuiteSelectionDetails` records how suite selection selected 1 suite.

    These details are part of the build details of a pipeline run; a user of the suite needs only its `BenchmarkSuite`.

    Attributes:
        benchmark_suite: The selected suite.
        quota_fulfillments: The `QuotaFulfillment` of each of the suite's quotas; empty for a suite selected without
            quotas.
        diversity: The diversity score of the suite's own test problems, by the objective of the `SuiteSelector` of the
            suite's series.
    """

    benchmark_suite: BenchmarkSuite
    quota_fulfillments: tuple[QuotaFulfillment, ...]
    diversity: float

    def to_json_values(self) -> dict[str, Any]:
        """Return the details as JSON values, 1 key per attribute."""
        return {
            "benchmark_suite": self.benchmark_suite.to_json_values(),
            "quota_fulfillments": [asdict(fulfillment) for fulfillment in self.quota_fulfillments],
            "diversity": self.diversity,
        }

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_json_values(cls, json_values: dict[str, Any]) -> Self:
        """Return the details that the output of `to_json_values` holds."""
        return cls(
            benchmark_suite=BenchmarkSuite.from_json_values(json_values["benchmark_suite"]),
            quota_fulfillments=tuple(
                QuotaFulfillment(**fulfillment_values) for fulfillment_values in json_values["quota_fulfillments"]
            ),
            diversity=json_values["diversity"],
        )
