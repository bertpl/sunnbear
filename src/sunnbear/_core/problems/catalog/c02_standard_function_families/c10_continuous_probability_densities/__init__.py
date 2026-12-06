"""This category holds the densities of continuous probability distributions, grouped by their support.

Every formula is ``p(x - c) - p(r)``, with ``p`` the textbook density on its own x-axis, at scale 1 and without its
normalizing constant:

- ``r`` is the location of the root on that axis at ``c = 0``, and ``p(r)``, the level of the root, is the value of
  ``p`` there;
- ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound, as multiples of ``|r|``, the
  root's distance to 0: the interval is ``[r - d1*|r|, r + d2*|r|]``, and a distance of 1 puts a bound on 0, the
  density's origin or the end of its support;
- ``c`` shifts the density, so the root lies at ``x = r + c``.

The distances are relative to ``|r|``, so that logarithmic axes of ``d1`` and ``d2`` give intervals equally narrow
relative to ``|r|`` at every ``r``; bounds on logarithmic axes of the density's own x-axis would rarely come close to a
root far from 0.

A bell has a 2nd root on its other flank, at the same level. A tuple is valid only when, at ``c = 0``, ``f`` has
opposite signs at the 2 bounds, which leaves that 2nd root out of the interval.

A tuple is also valid only when its level ``p(r)`` is at least ``2^-1000``. Next to the root, ``f`` is the level times
a small factor, so a subnormal level would round ``f`` to 0 on both sides of the root.

Each formula computes ``f`` as ``p(r)*expm1(D)``, with ``D = log p(x - c) - log p(r)`` written in a form that keeps
full precision next to the root, so ``f`` is not 0 on a band of floats around it.

The formulas have no scale parameter, because the benchmark's ``xtol`` is a fixed fraction of the interval's width: a
density scaled along x by a factor ``s`` gives the test problem of ``r`` scaled by ``s``, at the same ``d1`` and ``d2``.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_whole_line_support


class ContinuousProbabilityDensities(FormulaCategory):
    """`ContinuousProbabilityDensities` is the category of the densities of continuous probability distributions."""

    number = (2, 10)
    name = "Continuous probability densities"
    description = (
        "Densities of continuous probability distributions, shifted down by their value at the root, with the root on "
        "a flank of the density, grouped by the density's support."
    )
