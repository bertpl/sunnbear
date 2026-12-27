"""This module holds the density and CDF functions of the wrapped Cauchy distribution.

The density functions use ``p(y) = 1/(sinh(gamma/2)^2 + sin(y/2)^2)``, the density without its normalizing constant
``sinh(gamma)/(4*pi)``, with its mode at 0. ``gamma`` is the scale of the Cauchy density that ``p`` wraps around the
circle: a narrow peak when small, a flat wave when large.

The identity ``sin(y/2)^2 - sin(r/2)^2 = sin(offset/2)*sin(r + offset/2)``, with ``offset = y - r``, gives the
ratio and the difference of 2 values of ``p`` with full precision next to ``offset = 0``.

The CDF on ``[-pi, pi]`` has the closed form ``F(y) = 1/2 + atan(tan(y/2)/t)/pi``, with ``t = tanh(gamma/2)``. The CDF
functions compute the CDF, and the difference of 2 of its values, with a single call of `math.atan2`, which keeps full
precision in both tails and next to ``offset = 0``. They do not continue the distribution periodically.
"""

import math

import numba


@numba.njit
def wrapped_cauchy_reciprocal_density(y: float, gamma: float) -> float:
    """Return ``1/p(y) = sinh(gamma/2)^2 + sin(y/2)^2``."""
    return math.sinh(0.5 * gamma) ** 2 + math.sin(0.5 * y) ** 2


@numba.njit
def wrapped_cauchy_log_density(y: float, gamma: float) -> float:
    """Return ``log p(y) = -log(sinh(gamma/2)^2 + sin(y/2)^2)``."""
    return -math.log(wrapped_cauchy_reciprocal_density(y, gamma))


@numba.njit
def wrapped_cauchy_log_density_ratio(offset: float, r: float, gamma: float) -> float:
    """Return ``log p(r + offset) - log p(r)``, with full precision next to ``offset = 0``.

    The difference is ``-log1p(sin(offset/2)*sin(r + offset/2)*p(r))``.
    """
    return -math.log1p(
        math.sin(0.5 * offset) * math.sin(r + 0.5 * offset) / wrapped_cauchy_reciprocal_density(r, gamma)
    )


@numba.njit
def wrapped_cauchy_log_density_derivative(y: float, gamma: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-sin(y)/2*p(y)``."""
    return -0.5 * math.sin(y) / wrapped_cauchy_reciprocal_density(y, gamma)


@numba.njit
def wrapped_cauchy_density_difference(offset: float, r: float, gamma: float) -> float:
    """Return ``p(r + offset) - p(r)``, with full precision next to ``offset = 0``.

    The difference is computed as 1 product, ``-sin(offset/2)*sin(r + offset/2)*p(r + offset)*p(r)``.
    """
    reciprocal_density_at_root = wrapped_cauchy_reciprocal_density(r, gamma)
    reciprocal_density = wrapped_cauchy_reciprocal_density(r + offset, gamma)
    return -math.sin(0.5 * offset) * math.sin(r + 0.5 * offset) / (reciprocal_density * reciprocal_density_at_root)


@numba.njit
def wrapped_cauchy_log_normalized_density(y: float, gamma: float) -> float:
    """Return the log of the normalized density, ``log p(y) + log(sinh(gamma)/(4*pi))``, for ``-pi <= y <= pi``.

    ``log(sinh(gamma))`` is computed as ``gamma - log(2) + log(-expm1(-2*gamma))``, finite for every ``gamma > 0``.
    """
    log_sinh_gamma = gamma - math.log(2.0) + math.log(-math.expm1(-2.0 * gamma))
    return wrapped_cauchy_log_density(y, gamma) + log_sinh_gamma - math.log(4.0 * math.pi)


@numba.njit
def wrapped_cauchy_cdf(y: float, gamma: float) -> float:
    """Return the CDF at ``-pi <= y <= pi``, with its relative precision also where it is small.

    The CDF ``1/2 + atan(tan(y/2)/t)/pi`` equals ``atan2(t*cos(y/2), -sin(y/2))/pi``, with ``t = tanh(gamma/2)``: the
    angle lies in ``[0, pi]``, and next to ``y = -pi`` it is small and keeps its relative precision.
    """
    return math.atan2(math.tanh(0.5 * gamma) * math.cos(0.5 * y), -math.sin(0.5 * y)) / math.pi


@numba.njit
def wrapped_cauchy_cdf_difference(offset: float, r: float, gamma: float) -> float:
    """Return ``F(r + offset) - F(r)`` for ``-pi < r < pi``, with full precision for every ``offset``.

    Past a support end, ``F`` is 0 or 1. Inside the support, with ``A = tan(y/2)/t`` and ``B = tan(r/2)/t``, the
    difference is ``(atan(A) - atan(B))/pi``, and ``atan(A) - atan(B) = atan2(A - B, 1 + A*B)``, exactly. Both
    arguments, multiplied by ``t*cos(y/2)*cos(r/2) > 0``, become ``sin(offset/2)`` and ``t*cos(y/2)*cos(r/2) +
    sin(y/2)*sin(r/2)/t``; the 1st keeps full precision next to ``offset = 0``, and the 2nd does not cancel there.
    """
    y = r + offset
    if y <= -math.pi:
        return -wrapped_cauchy_cdf(r, gamma)
    elif y >= math.pi:
        # 1 - F(r) = F(-r), by the density's symmetry
        return wrapped_cauchy_cdf(-r, gamma)
    else:
        t = math.tanh(0.5 * gamma)
        denominator = t * math.cos(0.5 * y) * math.cos(0.5 * r) + math.sin(0.5 * y) * math.sin(0.5 * r) / t
        return math.atan2(math.sin(0.5 * offset), denominator) / math.pi
