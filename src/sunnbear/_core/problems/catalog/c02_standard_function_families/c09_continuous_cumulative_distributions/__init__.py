"""This category holds the CDFs of continuous probability distributions, grouped by their support.

A distribution belongs to the group of the largest support that its parameters allow, apart from shifting and scaling.

This category holds the same distributions as the category "Continuous probability densities", in the same order of
subcategories and formulas. Each formula takes the parameters of its density's formula.

Every formula is ``F(u) - F(r)``, with ``F`` the CDF of a distribution at scale 1 and ``u`` the position of ``x`` on the
distribution's own x-axis:

- ``r`` is the location of the root on that axis at ``c = 0``;
- ``d1`` and ``d2`` are the distances from the root to the bounds, as the category of the densities defines them;
- ``c`` acts on ``x`` as in the density's formula, so the root lies at ``x = r + c``.

A CDF increases from 0 to 1, so ``f`` has 1 root and no pole.

A tuple is valid only when the density at the root, the CDF's slope there, is at least ``2^-1000``: next to the root,
``f`` is that slope times a small factor, so a subnormal slope would round ``f`` to 0 on both sides of the root.

Next to the root, the 2 values of ``F`` nearly cancel. Most formulas compute ``f`` with their distribution's
``<name>_cdf_difference`` in `sunnbear._core.utils.math_functions.distributions`, which `make_cdf_difference` builds:
next to the root, ``<name>_cdf_difference`` integrates the density. A formula that computes ``f`` another way states
how in its own docstring.

Like the formulas of the densities, these formulas have no scale parameter; the docstring of the densities' category
gives the reason.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_cdf_whole_line_support, c02_cdf_half_line_support, c03_cdf_bounded_support


class ContinuousCumulativeDistributions(FormulaCategory):
    """`ContinuousCumulativeDistributions` is the category of the CDFs of continuous probability distributions."""

    number = (2, 9)
    name = "Continuous cumulative distributions"
    description = (
        "Cumulative distribution functions of continuous probability distributions, shifted down by their value at "
        "the root, grouped by the distribution's support."
    )
