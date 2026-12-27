"""This package holds the Airy functions, the Scorer functions, and the derivatives of both.

The Airy functions ``Ai`` and ``Bi`` are the 2 standard solutions of ``y'' = x*y`` (DLMF 9.2.1). The Scorer functions
``Gi`` and ``Hi`` solve the same equation with a constant added, ``y'' = x*y - 1/pi`` and ``y'' = x*y + 1/pi`` (DLMF
9.12.1), and add up to ``Bi``. With ``zeta = 2/3*|x|^(3/2)``:

- **for ``x < 0``,** ``Ai``, ``Bi`` and ``Gi`` have waves with a phase close to ``zeta``. To the left, the waves get
  closer together and lower, while the waves of ``Ai'``, ``Bi'`` and ``Gi'`` get higher. ``Hi`` has no waves, and rises
  slowly, like ``-1/(pi*x)``;
- **for ``x > 0``,** ``Ai`` decays like ``exp(-zeta)``, ``Bi`` and ``Hi`` grow like ``exp(zeta)``, and ``Gi`` falls
  slowly, like ``1/(pi*x)``.

The package's public functions come from these modules:

- `airy`: ``Ai`` and ``Bi`` with their derivatives; the difference of 2 values of each of these 4 functions; and ``Ai``
  and ``Bi`` at ``r + offset`` without rounding the sum to a float64;
- `scorer`: ``Gi`` and ``Hi`` with their derivatives, and the difference of 2 values of ``Gi`` and of ``Hi``;
- `zeros_and_extrema`: the zeros of ``Ai`` and ``Bi``, and the extrema of ``Gi``.

These modules serve the modules above, each with 1 way to compute the functions:

- `maclaurin_series`: the Maclaurin series in double-double arithmetic, for a moderate ``|x|``;
- `airy_large_arguments`: the asymptotic expansions of the Airy functions, and for ``Ai`` at a large positive ``x``,
  Steed's continued fraction for the modified Bessel function ``K``, which gives ``Ai``;
- `scorer_tail`: the asymptotic series of ``Gi`` for a large ``x``, and of ``Hi`` for a large ``-x``;
- `taylor_series`: the difference of 2 values, and the value at ``r + offset``, each as a Taylor series next to the
  point of expansion.

A public function for the difference ``F(x) - F(r)`` takes both ``x`` and ``offset = x - r``:

- next to ``r``, it uses only ``offset``, which the caller computes, such as with `offset_from_root`, without the error
  of subtracting 2 rounded values;
- elsewhere, it uses ``x``, because ``r + offset`` would lose digits of ``x`` where ``|r|`` is far larger than
  ``|x|``.

The functions reach this accuracy:

- ``Ai``, ``Bi`` and their derivatives are within 6 ulps;
- ``Gi`` and ``Hi`` are within 15 ulps, except next to a zero of ``Gi`` left of -14.5, where the error stays below 1e-15
  times the height of the waves;
- the derivatives of ``Gi`` and ``Hi`` are within 12 ulps for ``|x|`` up to 8 and above 20, except next to a zero of
  ``Gi'`` on the waves; for ``|x|`` from 8 to 20, their relative error can be larger, up to 2e-13 around
  ``|x| = 14.5``.

Sources: the function ``CF2_ik`` of Boost.Math's ``bessel_ik.hpp``, for Steed's continued fraction; the formulas of the
NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/9).
"""

from .airy import (
    airy_ai_and_derivative,
    airy_ai_derivative_difference,
    airy_ai_difference,
    airy_ai_of_sum,
    airy_bi_and_derivative,
    airy_bi_derivative_difference,
    airy_bi_difference,
    airy_bi_of_sum,
)
from .scorer import scorer_gi_and_derivative, scorer_gi_difference, scorer_hi_and_derivative, scorer_hi_difference
from .zeros_and_extrema import airy_ai_zero, airy_bi_zero, scorer_gi_extremum_left_of_maximum

__all__ = [
    "airy_ai_and_derivative",
    "airy_ai_derivative_difference",
    "airy_ai_difference",
    "airy_ai_of_sum",
    "airy_ai_zero",
    "airy_bi_and_derivative",
    "airy_bi_derivative_difference",
    "airy_bi_difference",
    "airy_bi_of_sum",
    "airy_bi_zero",
    "scorer_gi_and_derivative",
    "scorer_gi_difference",
    "scorer_gi_extremum_left_of_maximum",
    "scorer_hi_and_derivative",
    "scorer_hi_difference",
]
