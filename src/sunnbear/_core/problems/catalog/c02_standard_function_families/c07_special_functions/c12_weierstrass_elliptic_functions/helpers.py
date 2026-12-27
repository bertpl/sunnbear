r"""This module holds what the formulas of the Weierstrass functions share: their lattice, their poles and their limits.

The functions belong to a lattice, the set of all sums of whole multiples of 2 periods. One period is 2, along the real
axis. The other, along the imaginary axis, is ``-2*i*ln(q)/pi``, with ``q`` the nome, a number between 0 and 1.

The points of the lattice are the poles of the functions ``p`` and ``zeta``, and the zeros of ``sigma``. On the real
axis, they are the even numbers.

The formulas take ``q1 = 1 - q`` as a parameter, not ``q``, because ``q`` as a float64 cannot come closer to 1 than
about 1e-16.
"""

import math

import numba

from sunnbear._core.utils.double_double import DoubleDouble, two_sum

# An interval ends at most this many periods from 0, so that x stays far below 2^50, above which the 3 functions of
# `math_functions` return NaN.
HIGHEST_N_PERIODS = 2.0**36
# At this q1, the nome is exp(-pi) and both periods have the length 2, so the lattice is square and the functions have
# closed-form values, which the formulas' test cases use.
Q1_OF_SQUARE_LATTICE = -math.expm1(-math.pi)
# `argument_moved_off_poles` keeps this distance from the poles. It is far smaller than the distance of any bound of a
# recipe from a pole, and ``p`` is only about 2^120 at that distance.
_LOWEST_DISTANCE_FROM_POLE = 2.0**-60


# ==================================================================================================
#  Argument of the functions
# ==================================================================================================
@numba.njit
def argument_moved_off_poles(u: float) -> DoubleDouble:
    """Return ``u``, or the nearest even number plus 2^-60 if ``u`` lies closer than 2^-60 to that even number.

    The functions ``p`` and ``zeta`` have their poles at the even numbers, so they are finite at the result. No float64
    lies 2^-60 right of an even number other than 0, so the result is a double-double.
    """
    nearest_pole = 2.0 * math.floor(0.5 * u + 0.5)
    if abs(u - nearest_pole) < _LOWEST_DISTANCE_FROM_POLE:
        return two_sum(nearest_pole, _LOWEST_DISTANCE_FROM_POLE)
    else:
        return DoubleDouble(u, 0.0)


# ==================================================================================================
#  Presentation
# ==================================================================================================
# These are the definitions of ``p`` with its lattice. The definitions of ``zeta`` are the same ones plus that of
# ``zeta`` itself.
WEIERSTRASS_P_DEFINITIONS = (
    (r"\tmp{\omega}_{j, k}", r"2 j - \frac{2 i \ln(1 - \param{q1})}{\pi} k"),
    (
        r"\fn{\wp}(\x)",
        r"\frac{1}{\x^2} + \sum_{(j, k) \ne (0, 0)} \left(\frac{1}{(\x - \tmp{\omega}_{j, k})^2} - "
        r"\frac{1}{\tmp{\omega}_{j, k}^2}\right)",
    ),
)
WEIERSTRASS_ZETA_DEFINITIONS = (*WEIERSTRASS_P_DEFINITIONS, (r"\fn{\zeta}'(\x)", r"-\fn{\wp}(\x)"))

Q1_MEANING = (
    r"$1 - q$, the distance of the nome $q$ to 1. The nome sets the lattice, and with it the form of the function."
)
LATTICE_NOTE = (
    r"The numbers $\tmp{\omega}_{j, k}$, for all integers $j$ and $k$ and with $i$ the imaginary unit, form a lattice "
    r"in the complex plane. Its 2 periods are 2 and the imaginary number $\tmp{\omega}_{0, 1}$, whose absolute value "
    r"falls as the nome $q = 1 - \param{q1}$ nears 1."
)


def argument_moved_off_poles_note(argument_latex: str) -> str:
    r"""Return the note on what `argument_moved_off_poles` does next to a pole.

    Args:
        argument_latex: The argument of the function, as LaTeX without dollar signs, such as ``\x - \c``.
    """
    return (
        rf"The poles are the even numbers. Where ${argument_latex}$ lies closer than $2^{{-60}}$ to an even number, "
        r"the formula evaluates the function $2^{-60}$ right of that number, so that $f$ is finite at every $\x$."
    )
