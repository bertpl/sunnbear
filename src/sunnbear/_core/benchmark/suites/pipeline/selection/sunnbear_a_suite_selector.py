"""`SunnbearASuiteSelector` selects the benchmark suites of the a-series."""

from sunnbear._core.benchmark.suites.benchmark_suite import SB_A_SERIES

from .sunnbear_suite_selector import SunnbearSuiteSelector


# ==================================================================================================
#  SunnbearASuiteSelector
# ==================================================================================================
class SunnbearASuiteSelector(SunnbearSuiteSelector):
    """A `SunnbearASuiteSelector` selects the suites of the a-series, the largest one from all candidates."""

    series = SB_A_SERIES
