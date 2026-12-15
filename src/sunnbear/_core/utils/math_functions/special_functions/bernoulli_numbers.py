"""This module holds the Bernoulli numbers of even index, as exact fractions, for the series of the package.

Stirling's series of ``ln Gamma`` and the Euler-Maclaurin sum of the Riemann zeta function both have the terms
``B_2k`` of the Bernoulli numbers in their coefficients.
"""

from fractions import Fraction

# `BERNOULLI_NUMBERS_2_TO_30[k - 1]` is the Bernoulli number B_2k, for k = 1 to 15 (DLMF 24.2.1, Table 24.2.1).
BERNOULLI_NUMBERS_2_TO_30 = (
    Fraction(1, 6),
    Fraction(-1, 30),
    Fraction(1, 42),
    Fraction(-1, 30),
    Fraction(5, 66),
    Fraction(-691, 2730),
    Fraction(7, 6),
    Fraction(-3617, 510),
    Fraction(43867, 798),
    Fraction(-174611, 330),
    Fraction(854513, 138),
    Fraction(-236364091, 2730),
    Fraction(8553103, 6),
    Fraction(-23749461029, 870),
    Fraction(8615841276005, 14322),
)
