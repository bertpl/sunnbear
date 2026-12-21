"""This module holds the problems of Tables II to VII of Le (1985), each with the paper's evaluation count for LZ4.

`ROWS` pairs each problem with the tolerance function of its table's stopping criterion.
"""

from dataclasses import dataclass

from tests.solvers.paper_problems import UNSTATED_RUN_DETAILS, PaperProblem
from tests.solvers.paper_problems.le import LeFunctions1To12Problem

_STEP_OUT_OF_THE_INTERVAL_DEVIATION_REASON = (
    "`LZ4` bisects where a Newton step points out of the interval, which the paper's step 4.3 does not test; without "
    "that test, the solve takes the published 79 evaluations"
)
_UNDERFLOW_DEVIATION_REASON = (
    "the paper's computer, a CDC Cyber 171, underflows to 0 below about 3e-294, where float64 does not; the paper "
    "mentions underflows on this problem, and with that underflow the solve takes the published 41 evaluations"
)

TABLE_II = [
    LeFunctions1To12Problem.F1_N1.with_n_fevals(10),
    LeFunctions1To12Problem.F1_N2.with_n_fevals(10),
    LeFunctions1To12Problem.F1_N3.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N4.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N5.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N6.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N7.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N8.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N9.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N10.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N11.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N12.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N13.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N14.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N15.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N16.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N17.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N18.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N19.with_n_fevals(9),
]

TABLE_III = [
    LeFunctions1To12Problem.F2_AM40_BM1.with_n_fevals(12),
    LeFunctions1To12Problem.F2_AM100_BM2.with_n_fevals(14),
    LeFunctions1To12Problem.F2_AM200_BM3.with_n_fevals(14),
]

TABLE_IV = [
    LeFunctions1To12Problem.F3_I1_A02_N4.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I1_A02_N6.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I1_A02_N8.with_n_fevals(12),
    LeFunctions1To12Problem.F3_I1_A02_N10.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I1_A02_N12.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I1_A1_N4.with_n_fevals(9),
    LeFunctions1To12Problem.F3_I1_A1_N6.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I1_A1_N8.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I1_A1_N10.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I1_A1_N12.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I2_A1_N8.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I2_A1_N10.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I2_A1_N12.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I2_A1_N14.with_n_fevals(11),
]

TABLE_V_CRITERION_D = [
    LeFunctions1To12Problem.F4.with_n_fevals(7),
    LeFunctions1To12Problem.F5_N1.with_n_fevals(7),
    LeFunctions1To12Problem.F5_N2.with_n_fevals(7, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F5_N3.with_n_fevals(8),
    LeFunctions1To12Problem.F5_N4.with_n_fevals(9),
    LeFunctions1To12Problem.F6_N1.with_n_fevals(7),
    LeFunctions1To12Problem.F6_N5.with_n_fevals(8, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F6_N10.with_n_fevals(5, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F7_N1.with_n_fevals(8, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F7_N5.with_n_fevals(9),
    LeFunctions1To12Problem.F7_N10.with_n_fevals(9, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F8_N1.with_n_fevals(8),
    LeFunctions1To12Problem.F8_N4.with_n_fevals(8, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F8_N8.with_n_fevals(7),
    LeFunctions1To12Problem.F9_N1.with_n_fevals(9, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F9_N5.with_n_fevals(9),
    LeFunctions1To12Problem.F9_N10.with_n_fevals(10),
]

TABLE_V_CRITERION_E = [
    LeFunctions1To12Problem.F4.with_n_fevals(7),
    LeFunctions1To12Problem.F5_N1.with_n_fevals(7),
    LeFunctions1To12Problem.F5_N5.with_n_fevals(8),
    LeFunctions1To12Problem.F5_N15.with_n_fevals(10),
    LeFunctions1To12Problem.F5_N20.with_n_fevals(10),
    LeFunctions1To12Problem.F6_N2.with_n_fevals(6),
    LeFunctions1To12Problem.F6_N5.with_n_fevals(6),
    LeFunctions1To12Problem.F6_N15.with_n_fevals(6, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F6_N20.with_n_fevals(6),
    LeFunctions1To12Problem.F7_N2.with_n_fevals(2),
    LeFunctions1To12Problem.F7_N5.with_n_fevals(8),
    LeFunctions1To12Problem.F7_N15.with_n_fevals(9),
    LeFunctions1To12Problem.F7_N20.with_n_fevals(10),
    LeFunctions1To12Problem.F8_N2.with_n_fevals(8),
    LeFunctions1To12Problem.F8_N5.with_n_fevals(7),
    LeFunctions1To12Problem.F8_N15.with_n_fevals(6),
    LeFunctions1To12Problem.F8_N20.with_n_fevals(6),
    LeFunctions1To12Problem.F9_N1.with_n_fevals(7),
    LeFunctions1To12Problem.F9_N5.with_n_fevals(8),
    LeFunctions1To12Problem.F9_N10.with_n_fevals(9),
    LeFunctions1To12Problem.F9_N15.with_n_fevals(9),
    LeFunctions1To12Problem.F9_N20.with_n_fevals(10),
    LeFunctions1To12Problem.F10_N2.with_n_fevals(8),
    LeFunctions1To12Problem.F10_N5.with_n_fevals(9),
    LeFunctions1To12Problem.F10_N15.with_n_fevals(11),
    LeFunctions1To12Problem.F10_N20.with_n_fevals(11),
]

TABLE_VI = [
    LeFunctions1To12Problem.F11_N3.with_n_fevals(57),
    LeFunctions1To12Problem.F11_N5.with_n_fevals(
        79,
        deviation=4,
        reason=_STEP_OUT_OF_THE_INTERVAL_DEVIATION_REASON,
        observation="the solve takes 4 evaluations fewer",
    ),
    LeFunctions1To12Problem.F11_N7.with_n_fevals(50),
    LeFunctions1To12Problem.F11_N9.with_n_fevals(50),
    LeFunctions1To12Problem.F11_N19.with_n_fevals(50),
    LeFunctions1To12Problem.F11_N25.with_n_fevals(
        41,
        deviation=5,
        reason=_UNDERFLOW_DEVIATION_REASON,
        observation="the solve takes 5 evaluations more",
    ),
]

TABLE_VII = [
    LeFunctions1To12Problem.F12.with_n_fevals(11),
]


# ==================================================================================================
#  The paper's tolerance functions
# ==================================================================================================
@dataclass(frozen=True)
class ToleranceFunction:
    """`ToleranceFunction` is a tolerance function of the paper, ``delta(x) = eps_1*|x| + eps_2``."""

    eps_1: float
    eps_2: float

    def __call__(self, x: float) -> float:
        """Return ``delta(x)``."""
        return self.eps_1 * abs(x) + self.eps_2

    def __str__(self) -> str:
        """Return the formula, which names the tolerance function in a test's id."""
        return f"delta={self.eps_1:.3g}*|x|+{self.eps_2:.3g}"


CRITERION_A = ToleranceFunction(eps_1=2.0 * 16.0**-7, eps_2=1e-10)
CRITERION_B = ToleranceFunction(eps_1=2e-8, eps_2=1e-8)
CRITERION_C = ToleranceFunction(eps_1=2e-7, eps_2=1e-7)
CRITERION_D = ToleranceFunction(eps_1=1e-14, eps_2=1e-14)
CRITERION_E = ToleranceFunction(eps_1=3e-8, eps_2=3e-8)

ROWS: list[tuple[PaperProblem, ToleranceFunction]] = [
    *((problem, CRITERION_A) for problem in TABLE_II),
    *((problem, CRITERION_B) for problem in TABLE_III),
    *((problem, CRITERION_C) for problem in TABLE_IV),
    *((problem, CRITERION_D) for problem in TABLE_V_CRITERION_D),
    *((problem, CRITERION_E) for problem in TABLE_V_CRITERION_E),
    *((problem, CRITERION_D) for problem in TABLE_VI),
    *((problem, CRITERION_D) for problem in TABLE_VII),
]
