"""The suite detailed results stage, the fifth stage of the benchmark suite pipeline, solves the selected suites.

- `SuiteDetailedResultsStage`, in `stage`, stores the solves of the core solver configs on each series' largest suite;
- `SuiteDetailedResultsTask`, in `task`, solves the test problems of a batch in a worker.
"""

from .stage import SuiteDetailedResultsStage
from .task import SuiteDetailedResultsTask
