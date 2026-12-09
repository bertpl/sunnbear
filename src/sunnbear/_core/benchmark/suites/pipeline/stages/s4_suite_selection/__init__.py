"""Suite selection, the fourth stage of the benchmark suite pipeline, selects every benchmark suite.

`SuiteSelectionStage`, in `stage`, runs the `SuiteSelector` of each built-in series that has enough candidates for
its smallest size.
"""

from .stage import SuiteSelectionStage
