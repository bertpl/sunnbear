"""This category holds well-known functions for testing minimizers, in 1 dimension.

The optimization test functions are used to test methods that search for a function's minimum, not for its roots.
Each formula subtracts a level from such a function, so that it has roots.

Many of the functions are a smooth trend with waves on top. They differ in the trend and the waves:

- `AckleyFunction` has regular waves on a trend with a sharp cusp, which flattens out far from the cusp;
- `SchwefelFunction` has waves that get higher and wider with the distance from 0;
- `GriewankFunction` has regular waves on a parabola so wide that a level can have many roots;
- `GramacyLeeFunction` has ripples that get lower with x, on a quartic with a steep rise;
- `RastriginFunction` has regular, high waves on a parabola so steep that a level has only a few roots;
- `LevyFunction` has waves on a parabola that get higher as the parabola rises, so that the number of roots tends to
  grow with the level.

The other functions have no such trend:

- `ForresterFunction` has a triple root, a dip and a steep rise;
- `ShubertFunction` is periodic, with valleys of different depths in each period;
- `MichalewiczFunction` is nearly flat, except for valleys and hills that can be extremely narrow;
- `StyblinskiTangFunction` is a polynomial with 2 valleys of different depths and a hump between them.

**The interval.** The functions of Ackley, Griewank and Rastrigin are even, and Schwefel's function is odd. The
intervals of these 4 formulas start at 0, because the x-values left of 0 would add nothing new.

The Levy function is symmetric about its minimum at 1, so the interval of `LevyFunction` starts at 1.

The intervals of `ShubertFunction` and `StyblinskiTangFunction` start at the function's lowest minimum, and those of
`MichalewiczFunction` hold the center of its first valley. At ``c = 0``, f is negative at these points, because the
levels in the recipes lie above the function's values there.

**How c enters.** The formulas shift ``x`` by ``c``, except `SchwefelFunction`, which scales ``x`` for the reason in its
docstring.

**Precision at a low level.** As usually written, the functions of Ackley, Griewank and Rastrigin subtract values of
about the same size next to their minimum at 0. At a low level, f could then be exactly 0 at several x-values around its
root.

The formulas compute each of these 3 functions as a sum of 2 terms that are never negative, which loses no precision
next to the minimum.

The usual expression of the Levy function is already a sum of terms that are never negative. `LevyFunction` computes
each term from the offset of x from the minimum, because rounding ``1 + (x - 1)/4`` would lose digits of that offset.

`ShubertFunction` and `StyblinskiTangFunction` compute the function's height above a minimum, or its depth below a
maximum, from the offset of x from that point. So f keeps its precision at a level close to the function's value there.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_ackley_function,
    f02_schwefel_function,
    f03_griewank_function,
    f04_gramacy_lee_function,
    f05_rastrigin_function,
    f06_forrester_function,
    f07_levy_function,
    f08_shubert_function,
    f09_michalewicz_function,
    f10_styblinski_tang_function,
)


class OptimizationTestFunctions(FormulaCategory):
    """`OptimizationTestFunctions` is the category of well-known functions for testing minimizers."""

    number = (2, 15)
    name = "Optimization test functions"
    description = (
        "Well-known functions for testing minimizers, in 1 dimension: those of Ackley, Schwefel, Griewank, Gramacy and "
        "Lee, Rastrigin, Forrester, Levy, Shubert, Michalewicz, and Styblinski and Tang. Here, a level is subtracted "
        "from each function so that it has roots. Many of them have waves or several valleys, so that 1 level can have "
        "many roots."
    )
