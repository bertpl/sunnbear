"""This module holds `LeFunctions1To12Problem`, the test problems that come with an interval in 2 papers of Le (1985),
and `ToleranceFunction`, the formula of the tolerances in those papers. Each solver's tests add the evaluation counts of
its own paper.

The 2 papers define the same functions 1 to 12 with the same intervals:

- The SIAM paper: Le, D. (1985). Three new rapidly convergent algorithms for finding a zero of a function. SIAM
  Journal on Scientific and Statistical Computing 6(1), 193-208. Its section 5 defines the functions, and its Tables
  1 to 6 give the counts of LZ1, LZ2 and LZ3.
- The TOMS paper: Le, D. (1985). An efficient derivative-free method for solving nonlinear equations. ACM
  Transactions on Mathematical Software 11(3), 250-262. Its section 3 defines the functions, and its Tables II to VII
  give the counts of LZ4.

A problem's name holds the function's number and its parameters, e.g. ``5[n=15]``.
"""

import functools
import math
from collections.abc import Callable
from dataclasses import dataclass

from .problem import PaperProblem, PaperProblemEnum


# ==================================================================================================
#  The problems' functions
# ==================================================================================================
def _function_1(x: float) -> float:
    """Return function 1, ``-2 * sum((2i - 5)^2 / (x - i^2)^3)`` over ``i`` from 1 to 20."""
    return -2.0 * sum((2.0 * i - 5.0) ** 2 / (x - i * i) ** 3 for i in range(1, 21))


def _function_2(x: float, *, a: float, b: float) -> float:
    """Return function 2, ``a x exp(b x)``."""
    return a * x * math.exp(b * x)


def _function_3(x: float, *, a: float, n: float) -> float:
    """Return function 3, ``x^n - a``."""
    return x**n - a


def _function_5(x: float, *, n: float) -> float:
    """Return function 5, ``2 x exp(-n) - 2 exp(-n x) + 1``."""
    return 2.0 * x * math.exp(-n) - 2.0 * math.exp(-n * x) + 1.0


def _function_6(x: float, *, n: float) -> float:
    """Return function 6, ``(1 + (1 - n)^2) x - (1 - n x)^2``."""
    return (1.0 + (1.0 - n) ** 2) * x - (1.0 - n * x) ** 2


def _function_7(x: float, *, n: float) -> float:
    """Return function 7, ``x^2 - (1 - x)^n``."""
    return x * x - (1.0 - x) ** n


def _function_8(x: float, *, n: float) -> float:
    """Return function 8, ``(1 + (1 - n)^4) x - (1 - n x)^4``."""
    return (1.0 + (1.0 - n) ** 4) * x - (1.0 - n * x) ** 4


def _function_9(x: float, *, n: float) -> float:
    """Return function 9, ``(x - 1) exp(-n x) + x^n``."""
    return (x - 1.0) * math.exp(-n * x) + x**n


def _function_10(x: float, *, n: float) -> float:
    """Return function 10, ``(n x - 1) / ((n - 1) x)``."""
    return (n * x - 1.0) / ((n - 1.0) * x)


def _function_11(x: float, *, n: float) -> float:
    """Return function 11, ``x^n``, whose root at 0 has multiplicity ``n``."""
    return x**n


def _function_12(x: float) -> float:
    """Return function 12, ``x exp(-x^-2)``, extended by 0 at ``x = 0``."""
    if x == 0.0:
        return 0.0
    else:
        return x * math.exp(-(x**-2))


def _function_1_problem(n: int) -> PaperProblem:
    """Return the problem of function 1 on the interval between its poles ``n^2`` and ``(n + 1)^2``."""
    return PaperProblem(name=f"1[n={n}]", f=_function_1, a=n**2 + 1e-9, b=(n + 1) ** 2 - 1e-9)


def _function_2_problem(*, a: int, b: int) -> PaperProblem:
    """Return the problem of function 2 for the parameters ``a`` and ``b``, on ``[-9, 31]``."""
    function = functools.partial(_function_2, a=float(a), b=float(b))
    return PaperProblem(name=f"2[a={a},b={b}]", f=function, a=-9.0, b=31.0)


def _function_3_problem(*, a_term: float, n: int, a: float, b: float) -> PaperProblem:
    """Return the problem of function 3 on ``[a, b]``, with ``a_term`` as the function's parameter ``a``."""
    function = functools.partial(_function_3, a=a_term, n=float(n))
    return PaperProblem(name=f"3[a={a_term:g},n={n}] on [{a:g},{b:g}]", f=function, a=a, b=b)


def _function_problem_for_parameter_n(
    function_number: int, function: Callable[..., float], *, n: int, a: float, b: float
) -> PaperProblem:
    """Return the problem of ``function`` for the parameter ``n``, on ``[a, b]``."""
    return PaperProblem.for_each_n(function_number, function, a, b, ns=[n])[0]


# ==================================================================================================
#  The problems, in the order of the papers' functions
# ==================================================================================================
class LeFunctions1To12Problem(PaperProblemEnum):
    """`LeFunctions1To12Problem` holds the problems of the papers' functions 1 to 12, grouped by the tables that give
    their evaluation counts.

    A member's name holds the function's number and its parameters, e.g. ``F5_N15``, with ``M`` for a minus
    sign. For function 3, ``I1`` and ``I2`` are the intervals ``[0, 5]`` and ``[-0.95, 4.05]``, and ``A02`` is
    ``a = 0.2``.
    """

    # --------------------------------------------------------------------------
    #  Table 1 of the SIAM paper, Table II of the TOMS paper
    # --------------------------------------------------------------------------
    F1_N1 = _function_1_problem(1)
    F1_N2 = _function_1_problem(2)
    F1_N3 = _function_1_problem(3)
    F1_N4 = _function_1_problem(4)
    F1_N5 = _function_1_problem(5)
    F1_N6 = _function_1_problem(6)
    F1_N7 = _function_1_problem(7)
    F1_N8 = _function_1_problem(8)
    F1_N9 = _function_1_problem(9)
    F1_N10 = _function_1_problem(10)
    F1_N11 = _function_1_problem(11)
    F1_N12 = _function_1_problem(12)
    F1_N13 = _function_1_problem(13)
    F1_N14 = _function_1_problem(14)
    F1_N15 = _function_1_problem(15)
    F1_N16 = _function_1_problem(16)
    F1_N17 = _function_1_problem(17)
    F1_N18 = _function_1_problem(18)
    F1_N19 = _function_1_problem(19)

    # --------------------------------------------------------------------------
    #  Table 2 of the SIAM paper, Table III of the TOMS paper
    # --------------------------------------------------------------------------
    F2_AM40_BM1 = _function_2_problem(a=-40, b=-1)
    F2_AM100_BM2 = _function_2_problem(a=-100, b=-2)
    F2_AM200_BM3 = _function_2_problem(a=-200, b=-3)

    # --------------------------------------------------------------------------
    #  Table 3 of the SIAM paper, Table IV of the TOMS paper
    # --------------------------------------------------------------------------
    F3_I1_A02_N4 = _function_3_problem(a_term=0.2, n=4, a=0.0, b=5.0)
    F3_I1_A02_N6 = _function_3_problem(a_term=0.2, n=6, a=0.0, b=5.0)
    F3_I1_A02_N8 = _function_3_problem(a_term=0.2, n=8, a=0.0, b=5.0)
    F3_I1_A02_N10 = _function_3_problem(a_term=0.2, n=10, a=0.0, b=5.0)
    F3_I1_A02_N12 = _function_3_problem(a_term=0.2, n=12, a=0.0, b=5.0)
    F3_I1_A1_N4 = _function_3_problem(a_term=1.0, n=4, a=0.0, b=5.0)
    F3_I1_A1_N6 = _function_3_problem(a_term=1.0, n=6, a=0.0, b=5.0)
    F3_I1_A1_N8 = _function_3_problem(a_term=1.0, n=8, a=0.0, b=5.0)
    F3_I1_A1_N10 = _function_3_problem(a_term=1.0, n=10, a=0.0, b=5.0)
    F3_I1_A1_N12 = _function_3_problem(a_term=1.0, n=12, a=0.0, b=5.0)
    F3_I2_A1_N8 = _function_3_problem(a_term=1.0, n=8, a=-0.95, b=4.05)
    F3_I2_A1_N10 = _function_3_problem(a_term=1.0, n=10, a=-0.95, b=4.05)
    F3_I2_A1_N12 = _function_3_problem(a_term=1.0, n=12, a=-0.95, b=4.05)
    F3_I2_A1_N14 = _function_3_problem(a_term=1.0, n=14, a=-0.95, b=4.05)

    # --------------------------------------------------------------------------
    #  Table 4 of the SIAM paper, Table V of the TOMS paper
    # --------------------------------------------------------------------------
    F4 = PaperProblem(name="4", f=lambda x: math.sin(x) - 0.5, a=0.0, b=1.5)
    F5_N1 = _function_problem_for_parameter_n(5, _function_5, n=1, a=0.0, b=1.0)
    F5_N2 = _function_problem_for_parameter_n(5, _function_5, n=2, a=0.0, b=1.0)
    F5_N3 = _function_problem_for_parameter_n(5, _function_5, n=3, a=0.0, b=1.0)
    F5_N4 = _function_problem_for_parameter_n(5, _function_5, n=4, a=0.0, b=1.0)
    F5_N5 = _function_problem_for_parameter_n(5, _function_5, n=5, a=0.0, b=1.0)
    F5_N15 = _function_problem_for_parameter_n(5, _function_5, n=15, a=0.0, b=1.0)
    F5_N20 = _function_problem_for_parameter_n(5, _function_5, n=20, a=0.0, b=1.0)
    F6_N1 = _function_problem_for_parameter_n(6, _function_6, n=1, a=0.0, b=1.0)
    F6_N2 = _function_problem_for_parameter_n(6, _function_6, n=2, a=0.0, b=1.0)
    F6_N5 = _function_problem_for_parameter_n(6, _function_6, n=5, a=0.0, b=1.0)
    F6_N10 = _function_problem_for_parameter_n(6, _function_6, n=10, a=0.0, b=1.0)
    F6_N15 = _function_problem_for_parameter_n(6, _function_6, n=15, a=0.0, b=1.0)
    F6_N20 = _function_problem_for_parameter_n(6, _function_6, n=20, a=0.0, b=1.0)
    F7_N1 = _function_problem_for_parameter_n(7, _function_7, n=1, a=0.0, b=1.0)
    F7_N2 = _function_problem_for_parameter_n(7, _function_7, n=2, a=0.0, b=1.0)
    F7_N5 = _function_problem_for_parameter_n(7, _function_7, n=5, a=0.0, b=1.0)
    F7_N10 = _function_problem_for_parameter_n(7, _function_7, n=10, a=0.0, b=1.0)
    F7_N15 = _function_problem_for_parameter_n(7, _function_7, n=15, a=0.0, b=1.0)
    F7_N20 = _function_problem_for_parameter_n(7, _function_7, n=20, a=0.0, b=1.0)
    F8_N1 = _function_problem_for_parameter_n(8, _function_8, n=1, a=0.0, b=1.0)
    F8_N2 = _function_problem_for_parameter_n(8, _function_8, n=2, a=0.0, b=1.0)
    F8_N4 = _function_problem_for_parameter_n(8, _function_8, n=4, a=0.0, b=1.0)
    F8_N5 = _function_problem_for_parameter_n(8, _function_8, n=5, a=0.0, b=1.0)
    F8_N8 = _function_problem_for_parameter_n(8, _function_8, n=8, a=0.0, b=1.0)
    F8_N15 = _function_problem_for_parameter_n(8, _function_8, n=15, a=0.0, b=1.0)
    F8_N20 = _function_problem_for_parameter_n(8, _function_8, n=20, a=0.0, b=1.0)
    F9_N1 = _function_problem_for_parameter_n(9, _function_9, n=1, a=0.0, b=1.0)
    F9_N5 = _function_problem_for_parameter_n(9, _function_9, n=5, a=0.0, b=1.0)
    F9_N10 = _function_problem_for_parameter_n(9, _function_9, n=10, a=0.0, b=1.0)
    F9_N15 = _function_problem_for_parameter_n(9, _function_9, n=15, a=0.0, b=1.0)
    F9_N20 = _function_problem_for_parameter_n(9, _function_9, n=20, a=0.0, b=1.0)
    F10_N2 = _function_problem_for_parameter_n(10, _function_10, n=2, a=0.01, b=1.0)
    F10_N5 = _function_problem_for_parameter_n(10, _function_10, n=5, a=0.01, b=1.0)
    F10_N15 = _function_problem_for_parameter_n(10, _function_10, n=15, a=0.01, b=1.0)
    F10_N20 = _function_problem_for_parameter_n(10, _function_10, n=20, a=0.01, b=1.0)

    # --------------------------------------------------------------------------
    #  Table 5 of the SIAM paper, Table VI of the TOMS paper
    # --------------------------------------------------------------------------
    F11_N3 = _function_problem_for_parameter_n(11, _function_11, n=3, a=-1.0, b=10.0)
    F11_N5 = _function_problem_for_parameter_n(11, _function_11, n=5, a=-1.0, b=10.0)
    F11_N7 = _function_problem_for_parameter_n(11, _function_11, n=7, a=-1.0, b=10.0)
    F11_N9 = _function_problem_for_parameter_n(11, _function_11, n=9, a=-1.0, b=10.0)
    F11_N19 = _function_problem_for_parameter_n(11, _function_11, n=19, a=-1.0, b=10.0)
    F11_N25 = _function_problem_for_parameter_n(11, _function_11, n=25, a=-1.0, b=10.0)

    # --------------------------------------------------------------------------
    #  Table 6 of the SIAM paper, Table VII of the TOMS paper
    # --------------------------------------------------------------------------
    F12 = PaperProblem(name="12", f=_function_12, a=-1.0, b=4.0)


# ==================================================================================================
#  ToleranceFunction
# ==================================================================================================
@dataclass(frozen=True)
class ToleranceFunction:
    """`ToleranceFunction` is a tolerance function of the papers, ``delta(x) = eps_1*|x| + eps_2``."""

    eps_1: float
    eps_2: float

    def __call__(self, x: float) -> float:
        """Return ``delta(x)``."""
        return self.eps_1 * abs(x) + self.eps_2

    def __str__(self) -> str:
        """Return the formula, which names the tolerance function in a test's id."""
        return f"delta={self.eps_1:.3g}*|x|+{self.eps_2:.3g}"
