"""`build_interval_bounds_per_candidate` builds every candidate of the given formulas in the workers of a pool.

Building the candidates of 1 formula can take long, because its recipes can pick their parameter tuples with max-div. So
each formula is a separate task for the workers.
"""

from collections.abc import Sequence
from dataclasses import dataclass

from sunnbear._core.problems.core import Formula, ProblemId
from sunnbear._core.utils.worker_pool import WorkerPool

from .stage_information import IntervalBounds


def build_interval_bounds_per_candidate(
    formulas: Sequence[Formula], *, worker_pool: WorkerPool
) -> dict[ProblemId, IntervalBounds]:
    """Return the interval bounds of every candidate, by its id, in the order of `formulas` and of their candidates.

    Args:
        formulas: The formulas whose candidates to build.
        worker_pool: The pool that runs 1 task per formula. If it has more than 1 worker, its workers must be started
            and able to import the formulas' classes.

    Raises:
        ValueError: If a formula fails the checks of `Formula.build_all_candidates`.
    """
    tasks = {i_formula: _FormulaIntervalBoundsTask(formula) for i_formula, formula in enumerate(formulas)}
    interval_bounds_per_formula = dict(worker_pool.run(tasks))
    return {
        problem_id: interval_bounds
        for i_formula in range(len(formulas))
        for problem_id, interval_bounds in interval_bounds_per_formula[i_formula].items()
    }


@dataclass(frozen=True)
class _FormulaIntervalBoundsTask:
    """`_FormulaIntervalBoundsTask` builds the candidates of 1 formula."""

    formula: Formula

    def run(self) -> dict[ProblemId, IntervalBounds]:
        """Return the interval bounds of the formula's candidates, by their ids."""
        return {
            candidate.id: IntervalBounds(a=candidate.a, b=candidate.b)
            for candidate in self.formula.build_all_candidates()
        }
