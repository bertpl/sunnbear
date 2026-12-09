"""Suite selection, the fourth stage of the benchmark suite pipeline, selects every benchmark suite.

`SuiteSelectionStage`, in `stage`, runs the `SuiteSelector` of each built-in series that has enough candidates for
its smallest size. Each suite selector selects the largest suite of its series, then the suite of each smaller size
from the series' next larger suite.
"""

from .stage import SuiteSelectionStage
