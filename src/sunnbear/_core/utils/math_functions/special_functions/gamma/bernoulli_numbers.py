"""This module holds the Bernoulli numbers of even index, and the Bernoulli term factors of an Euler-Maclaurin sum."""

import math
from fractions import Fraction

# `BERNOULLI_NUMBERS_B2_B4_TO_B30[k - 1]` is the Bernoulli number B_2k, for k = 1 to 15 (DLMF 24.2.1, Table 24.2.1).
BERNOULLI_NUMBERS_B2_B4_TO_B30 = (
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

# `EULER_MACLAURIN_BERNOULLI_TERM_FACTORS[j - 1]` is the factor B_2j/(2j)! of the j-th Bernoulli term of an
# Euler-Maclaurin sum, with j from 1 on. The number of factors sets the accuracy of each sum that uses them.
EULER_MACLAURIN_BERNOULLI_TERM_FACTORS = tuple(
    float(b / math.factorial(2 * j)) for j, b in enumerate(BERNOULLI_NUMBERS_B2_B4_TO_B30[:12], start=1)
)
