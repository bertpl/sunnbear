"""This module finds the c-range of a candidate as candidate validation does."""

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation import calibrate_c_range
from sunnbear._core.problems.core import CandidateTestProblem, CRange


def c_range_or_rejection_reason(candidate: CandidateTestProblem) -> CRange | str:
    """Return the candidate's c-range for the shipped tuple set, or the reason that calibration rejects it."""
    return calibrate_c_range(candidate.xc_fun, candidate.a, candidate.b, mc_tuples=load_mc_tuples(max(MCTuplesSize)))
