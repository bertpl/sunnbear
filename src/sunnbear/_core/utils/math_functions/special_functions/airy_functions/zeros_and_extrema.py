"""This module finds the zeros of ``Ai`` and ``Bi``, and the extrema of ``Gi``.

The zeros of ``Ai`` and ``Bi`` are also the extrema of their derivatives, because ``y'' = x*y`` is 0 there.

Each function starts at the leading terms of an asymptotic expansion of the zero, which are within a few percent of it
also for the first zeros, and refines the start with Newton's method.
"""

import math

import numba

from .airy import airy_ai_and_derivative, airy_bi_and_derivative
from .scorer import scorer_gi_and_derivative

# Newton's method stops after a step below this fraction of x. The error left after a step is about the cube of that
# step's change of the phase of the waves, so it is below the spacing of the floats.
_RELATIVE_STEP_TOLERANCE = 1e-12


@numba.njit
def airy_ai_zero(m: float) -> float:
    """Return the `m`-th zero of ``Ai``, counted from the right, for an integer ``m >= 1``; NaN below -1e10."""
    # DLMF 9.9.6
    x = _approximate_airy_zero(0.375 * math.pi * (4.0 * m - 1.0))
    while True:
        ai, ai_derivative = airy_ai_and_derivative(x)
        step = ai / ai_derivative
        x -= step
        if not abs(step) > _RELATIVE_STEP_TOLERANCE * abs(x):
            return x


@numba.njit
def airy_bi_zero(m: float) -> float:
    """Return the `m`-th zero of ``Bi``, counted from the right, for an integer ``m >= 1``; NaN below -1e10."""
    # DLMF 9.9.10
    x = _approximate_airy_zero(0.375 * math.pi * (4.0 * m - 3.0))
    while True:
        bi, bi_derivative = airy_bi_and_derivative(x)
        step = bi / bi_derivative
        x -= step
        if not abs(step) > _RELATIVE_STEP_TOLERANCE * abs(x):
            return x


@numba.njit
def scorer_gi_extremum(m: float) -> float:
    """Return the `m`-th extremum of ``Gi`` left of its highest point, counted from the right, for ``m >= 1``.

    ``m`` is an integer. The result is NaN for an extremum below -1e10.

    The waves of ``Gi`` are those of ``Bi`` plus a slowly changing term, so the extremum lies close to the `m`-th zero
    of ``Bi'``.
    """
    # DLMF 9.9.12
    t = 0.375 * math.pi * (4.0 * m - 1.0)
    x = -math.pow(t, 2.0 / 3.0) * (1.0 - 7.0 / 48.0 / (t * t))
    while True:
        gi, gi_derivative = scorer_gi_and_derivative(x)
        # Gi'' = x*Gi - 1/pi (DLMF 9.12.1)
        step = gi_derivative / (x * gi - 1.0 / math.pi)
        x -= step
        if not abs(step) > _RELATIVE_STEP_TOLERANCE * abs(x):
            return x


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _approximate_airy_zero(t: float) -> float:
    """Return ``-t^(2/3)*(1 + 5/(48*t^2))``, the first 2 terms of the expansion of a zero in ``t`` (DLMF 9.9.18)."""
    return -math.pow(t, 2.0 / 3.0) * (1.0 + 5.0 / 48.0 / (t * t))
