"""This category holds the densities of continuous probability distributions, grouped by their support.

A distribution belongs to the group of the largest support that its parameters allow, apart from shifting and scaling:
the whole line, a half-line, or a bounded support, which is an interval or a circle.

The generalized extreme value distribution, for example, belongs to the group of the whole line, which is its support
when its shape is 0; for any other shape, its support has an end.

Every formula is ``p(u) - p(r)``, with ``p`` the textbook density on its own x-axis, at scale 1 and without its
normalizing constant, and ``u`` the position of ``x`` on that axis:

- ``r`` is the location of the root on that axis at ``c = 0``, and ``p(r)``, the level of the root, is the value of
  ``p`` there;
- ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound, as multiples of ``|r|``, the
  root's distance to 0: the interval is ``[r - d1*|r|, r + d2*|r|]``, and a distance of 1 puts a bound on 0, the
  density's origin or the end of its support. A density with 2 support ends measures ``d2`` as a multiple of
  ``upper end - r``, so ``d2 = 1`` puts the upper bound on the upper end;
- ``c`` shifts the density, ``u = x - c``, so the root lies at ``x = r + c``.

  In the groups of a half-line and of a bounded support, where the shift would move an end of the support toward the
  nearer bound of the interval, x is stretched about that end instead (`ShiftsOrStretchesX`), which also puts the root
  at ``x = r + c``.

The distances are relative to ``|r|``, and ``d2`` of a density with 2 support ends to ``upper end - r``, so that
logarithmic axes of ``d1`` and ``d2`` give intervals equally narrow relative to the root's distance to the origin or
the support's end at every ``r``.

A bell has a 2nd root on its other flank, at the same level. A tuple is valid only when, at ``c = 0``, ``f`` has
opposite signs at the 2 bounds, which leaves that 2nd root out of the interval.

A tuple is also valid only when its level ``p(r)`` is at least ``2^-1000``. Next to the root, ``f`` is the level times
a small factor, so a subnormal level would round ``f`` to 0 on both sides of the root.

Most formulas compute ``f`` as ``p(r)*expm1(D)``, with ``D = log p(u) - log p(r)`` written in a form that keeps full
precision next to the root, so ``f`` is not 0 on several consecutive floats around the root.

The module of each distribution in `sunnbear._core.utils.math_functions.distributions` computes ``D`` with its
``<name>_log_density_ratio``. A formula that computes ``f`` another way states how in its own docstring.

The formulas have no scale parameter, because the benchmark's ``xtol`` is a fixed fraction of the interval's width:
scaling the density along x by a factor ``s``, and its root ``r`` with it, gives the same test problem at the same
``d1`` and ``d2``.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_pdf_whole_line_support, c02_pdf_half_line_support, c03_pdf_bounded_support


class ContinuousProbabilityDensities(FormulaCategory):
    """`ContinuousProbabilityDensities` is the category of the densities of continuous probability distributions."""

    number = (2, 8)
    name = "Continuous probability densities"
    description = (
        "Densities of continuous probability distributions, shifted down by their value at the root, with the root on "
        "a flank of the density, grouped by the density's support."
    )
