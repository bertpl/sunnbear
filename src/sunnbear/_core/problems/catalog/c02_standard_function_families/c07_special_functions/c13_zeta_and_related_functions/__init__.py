"""This category holds the Riemann zeta function and functions related to it.

The other functions are related to the zeta function in these ways:

- the polylogarithm ``Li_s`` through its value at 1, which is ``zeta(s)`` for ``s > 1``;
- the Clausen function as the imaginary part of the polylogarithm on the unit circle;
- the Hurwitz zeta function as the zeta function with a shift in the terms of its sum;
- the Dirichlet eta function as the zeta function with alternating signs in its sum;
- the Hardy Z function as the zeta function on the critical line, times a complex number of absolute value 1 that makes
  it real.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_riemann_zeta_function,
    f02_polylogarithm,
    f03_clausen_function,
    f04_hurwitz_zeta_function,
    f05_dirichlet_eta_function,
    f06_hardy_z_function,
)


class ZetaAndRelatedFunctions(FormulaCategory):
    """`ZetaAndRelatedFunctions` is the category of the Riemann zeta function and functions related to it."""

    number = (2, 7, 13)
    name = "Zeta and related functions"
    description = (
        r"On the real line, the Riemann zeta function $\zeta$ falls from infinity at its pole $\x = 1$ toward its "
        r"limit 1 for a large $\x$. Between $\x = -2$ and the pole, $\zeta$ falls from 0 toward minus infinity. The "
        r"trivial zeros of $\zeta$ lie at the negative even integers, and the humps between them grow faster than any "
        r"exponential as $\x$ goes to $-\infty$. The polylogarithm, a family of functions that contains the logarithm, "
        r"has its root at 0, and depending on its order it goes to infinity at $\x = 1$ or stays finite there. The "
        r"Clausen function, the imaginary part of the polylogarithm on the unit circle, is a wave whose shape lies "
        r"between a sawtooth and a sine, with roots that are alternately steep and gentle. The Hurwitz zeta function "
        r"is $\zeta$ with a shift in the terms of its sum. Depending on that shift, it falls to 0 right of its pole at "
        r"1, or to a minimum from which it grows exponentially. The Dirichlet eta function is $\zeta$ with alternating "
        r"signs, which remove the pole, so 1 interval can hold both the growing waves on the left and the flat end on "
        r"the right. The Hardy Z function has the absolute value of $\zeta$ on the critical line, and swings around 0 "
        r"in irregular waves."
    )
