"""This module holds the problems of Tables 1 to 6 of Le (1985), each with the paper's evaluation count for LZ1.

`ROWS` pairs each problem with the tolerance function of its table's stopping criterion.
"""

from tests.solvers.paper_problems import UNSTATED_RUN_DETAILS, PaperProblem
from tests.solvers.paper_problems.le import LeFunctions1To12Problem, ToleranceFunction

_UNKNOWN_DEVIATION_REASON = (
    "the cause is unknown: eps_y is the paper's tolerance on function values, and every value of eps_y that ends the "
    "solve within the table's tolerance of the root gives a count that differs from the published one"
)
_UNDERFLOW_DEVIATION_REASON = (
    "the paper's computer, a CDC Cyber 72, underflows to 0 below about 3e-294, where float64 does not; the paper "
    "mentions underflows on this problem, and with that underflow the solve takes the published 63 evaluations"
)

TABLE_1 = [
    LeFunctions1To12Problem.F1_N1.with_n_fevals(11),
    LeFunctions1To12Problem.F1_N2.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N3.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N4.with_n_fevals(8, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F1_N5.with_n_fevals(8),
    LeFunctions1To12Problem.F1_N6.with_n_fevals(10),
    LeFunctions1To12Problem.F1_N7.with_n_fevals(10, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F1_N8.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N9.with_n_fevals(8, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F1_N10.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N11.with_n_fevals(8, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F1_N12.with_n_fevals(10),
    LeFunctions1To12Problem.F1_N13.with_n_fevals(10),
    LeFunctions1To12Problem.F1_N14.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N15.with_n_fevals(7, deviation=2, reason=_UNKNOWN_DEVIATION_REASON),
    LeFunctions1To12Problem.F1_N16.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N17.with_n_fevals(9),
    LeFunctions1To12Problem.F1_N18.with_n_fevals(8, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F1_N19.with_n_fevals(9),
]

TABLE_2 = [
    LeFunctions1To12Problem.F2_AM40_BM1.with_n_fevals(12),
    LeFunctions1To12Problem.F2_AM100_BM2.with_n_fevals(13),
    LeFunctions1To12Problem.F2_AM200_BM3.with_n_fevals(13),
]

TABLE_3 = [
    LeFunctions1To12Problem.F3_I1_A02_N4.with_n_fevals(9),
    LeFunctions1To12Problem.F3_I1_A02_N6.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I1_A02_N8.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I1_A02_N10.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I1_A02_N12.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I1_A1_N4.with_n_fevals(9),
    LeFunctions1To12Problem.F3_I1_A1_N6.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I1_A1_N8.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I1_A1_N10.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I1_A1_N12.with_n_fevals(11),
    LeFunctions1To12Problem.F3_I2_A1_N8.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I2_A1_N10.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I2_A1_N12.with_n_fevals(10),
    LeFunctions1To12Problem.F3_I2_A1_N14.with_n_fevals(11),
]

# Table 4 gives counts under 2 stopping criteria.
TABLE_4_CRITERION_D = [
    LeFunctions1To12Problem.F4.with_n_fevals(9, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F5_N1.with_n_fevals(9),
    LeFunctions1To12Problem.F5_N2.with_n_fevals(10),
    LeFunctions1To12Problem.F5_N3.with_n_fevals(10),
    LeFunctions1To12Problem.F5_N4.with_n_fevals(10),
    LeFunctions1To12Problem.F6_N1.with_n_fevals(6),
    LeFunctions1To12Problem.F6_N5.with_n_fevals(6, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F6_N10.with_n_fevals(6),
    LeFunctions1To12Problem.F7_N1.with_n_fevals(5),
    LeFunctions1To12Problem.F7_N5.with_n_fevals(10),
    LeFunctions1To12Problem.F7_N10.with_n_fevals(10, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F8_N1.with_n_fevals(10),
    LeFunctions1To12Problem.F8_N4.with_n_fevals(9, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F8_N8.with_n_fevals(10, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F9_N1.with_n_fevals(8, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F9_N5.with_n_fevals(10),
    LeFunctions1To12Problem.F9_N10.with_n_fevals(10),
]

TABLE_4_CRITERION_E = [
    LeFunctions1To12Problem.F4.with_n_fevals(7),
    LeFunctions1To12Problem.F5_N1.with_n_fevals(7),
    LeFunctions1To12Problem.F5_N5.with_n_fevals(8),
    LeFunctions1To12Problem.F5_N15.with_n_fevals(9),
    LeFunctions1To12Problem.F5_N20.with_n_fevals(10),
    LeFunctions1To12Problem.F6_N2.with_n_fevals(6, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F6_N5.with_n_fevals(6, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F6_N15.with_n_fevals(6),
    LeFunctions1To12Problem.F6_N20.with_n_fevals(6),
    LeFunctions1To12Problem.F7_N2.with_n_fevals(3),
    LeFunctions1To12Problem.F7_N5.with_n_fevals(8),
    LeFunctions1To12Problem.F7_N15.with_n_fevals(9),
    LeFunctions1To12Problem.F7_N20.with_n_fevals(9, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F8_N2.with_n_fevals(8),
    LeFunctions1To12Problem.F8_N5.with_n_fevals(6, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F8_N15.with_n_fevals(6),
    LeFunctions1To12Problem.F8_N20.with_n_fevals(6),
    LeFunctions1To12Problem.F9_N1.with_n_fevals(7),
    LeFunctions1To12Problem.F9_N5.with_n_fevals(8),
    LeFunctions1To12Problem.F9_N10.with_n_fevals(9),
    LeFunctions1To12Problem.F9_N15.with_n_fevals(8),
    LeFunctions1To12Problem.F9_N20.with_n_fevals(10),
    LeFunctions1To12Problem.F10_N2.with_n_fevals(8),
    LeFunctions1To12Problem.F10_N5.with_n_fevals(9),
    LeFunctions1To12Problem.F10_N15.with_n_fevals(11),
    LeFunctions1To12Problem.F10_N20.with_n_fevals(11),
]

TABLE_5 = [
    LeFunctions1To12Problem.F11_N3.with_n_fevals(40),
    LeFunctions1To12Problem.F11_N5.with_n_fevals(42),
    LeFunctions1To12Problem.F11_N7.with_n_fevals(53),
    LeFunctions1To12Problem.F11_N9.with_n_fevals(49),
    LeFunctions1To12Problem.F11_N19.with_n_fevals(56, deviation=1, reason=UNSTATED_RUN_DETAILS),
    LeFunctions1To12Problem.F11_N25.with_n_fevals(63, deviation=2, reason=_UNDERFLOW_DEVIATION_REASON),
]

TABLE_6 = [
    LeFunctions1To12Problem.F12.with_n_fevals(4, deviation=3, reason=_UNKNOWN_DEVIATION_REASON),
]


# ==================================================================================================
#  The tolerance functions of the paper's stopping criteria
# ==================================================================================================
# The paper chose each published result such that the final estimate lies within this tolerance of the root.
CRITERION_A = ToleranceFunction(eps_1=1e-8, eps_2=1e-10)
CRITERION_B = ToleranceFunction(eps_1=2e-8, eps_2=1e-8)
CRITERION_C = ToleranceFunction(eps_1=2e-7, eps_2=1e-7)
CRITERION_D = ToleranceFunction(eps_1=1e-14, eps_2=1e-14)
CRITERION_E = ToleranceFunction(eps_1=3e-8, eps_2=3e-8)

ROWS: list[tuple[PaperProblem, ToleranceFunction]] = [
    *((problem, CRITERION_A) for problem in TABLE_1),
    *((problem, CRITERION_B) for problem in TABLE_2),
    *((problem, CRITERION_C) for problem in TABLE_3),
    *((problem, CRITERION_D) for problem in TABLE_4_CRITERION_D),
    *((problem, CRITERION_E) for problem in TABLE_4_CRITERION_E),
    *((problem, CRITERION_D) for problem in TABLE_5),
    *((problem, CRITERION_D) for problem in TABLE_6),
]
