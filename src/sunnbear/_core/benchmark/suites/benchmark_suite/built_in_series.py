"""This module declares the series of benchmark suites that sunnbear builds, 1 constant per series.

`BUILT_IN_SERIES` lists every such series, in the order in which to present them, and `BUILT_IN_SERIES_BY_ID` finds
each by its `series_id`. Code that lists the series or looks up a suite's series goes through `BUILT_IN_SERIES` and
`BUILT_IN_SERIES_BY_ID`, so that a new series needs no change to that code.

The public API exposes the series through `built_in_benchmark_suite_series()`, so that `BUILT_IN_SERIES` and
`BUILT_IN_SERIES_BY_ID` stay private.
"""

from .benchmark_suite_series import BenchmarkSuiteSeries

SB_A_SERIES = BenchmarkSuiteSeries(
    series_id="sb-a",
    readable_name="a-series",
    summary=(
        "The a-series is the series to benchmark solvers on; it holds the most diverse test problems that sunnbear "
        "selects."
    ),
    name_format="sb-{size}a",
    sizes=(1024, 512, 256, 128, 64),
    # `sb-default` is an alias only: it names the suite to run when in doubt, and no code selects it by default.
    aliases_by_size={
        1024: ("sb-xlarge", "sb-default"),
        512: ("sb-large",),
        256: ("sb-medium",),
        128: ("sb-small",),
        64: ("sb-xsmall",),
    },
)
SB_B_SERIES = BenchmarkSuiteSeries(
    series_id="sb-b",
    readable_name="b-series",
    summary=(
        "The b-series is disjoint from the a-series and diversified with respect to it, so that a solver can be "
        "calibrated on the b-series' test problems and benchmarked on those of the a-series."
    ),
    name_format="sb-{size}b",
    sizes=(1024, 512, 256, 128, 64),
)

PUB_SERIES = BenchmarkSuiteSeries(
    series_id="pub",
    readable_name="pub-series",
    summary=(
        "The pub-series holds only published test problems, some modified so that they meet the benchmark suite "
        "inclusion conditions, for benchmarking solvers on published test problems alone."
    ),
    name_format="pub-{size}",
    sizes=(512, 256, 128, 64),
)

BUILT_IN_SERIES = (SB_A_SERIES, SB_B_SERIES, PUB_SERIES)
BUILT_IN_SERIES_BY_ID = {series.series_id: series for series in BUILT_IN_SERIES}


# ==================================================================================================
#  built_in_benchmark_suite_series
# ==================================================================================================
def built_in_benchmark_suite_series() -> tuple[BenchmarkSuiteSeries, ...]:
    """Return the series of benchmark suites that sunnbear builds, in the order in which to present them."""
    return BUILT_IN_SERIES
