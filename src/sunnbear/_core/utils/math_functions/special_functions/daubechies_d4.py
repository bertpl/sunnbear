"""This module holds the Daubechies D4 scaling function ``phi`` and the Daubechies D4 wavelet ``psi``.

``phi`` is the continuous function that is 0 outside ``(0, 3)`` and solves the refinement equation

    ``phi(x) = h0*phi(2*x) + h1*phi(2*x - 1) + h2*phi(2*x - 2) + h3*phi(2*x - 3)``,

scaled so that ``phi(x) + phi(x + 1) + phi(x + 2) = 1`` for ``0 <= x <= 1``. The coefficients are ``h0 = (1 + s)/4``,
``h1 = (3 + s)/4``, ``h2 = (3 - s)/4`` and ``h3 = (1 - s)/4``, with ``s = sqrt(3)``. ``phi`` has no closed form, but its
values at the integers are known: ``phi(1) = (1 + s)/2`` and ``phi(2) = (1 - s)/2``.

``psi`` is a sum of 4 values of ``phi``:

    ``psi(x) = h3*phi(2*x) - h2*phi(2*x - 1) + h1*phi(2*x - 2) - h0*phi(2*x - 3)``.

**How `daubechies_d4_scaling_function` evaluates phi.** For ``0 <= y < 1``, take the vector
``v(y) = (phi(y), phi(y + 1), phi(y + 2))``. Doubling ``y`` gives ``2*y = t + z``, where ``t`` is the first binary digit
of ``y``, 0 or 1, and ``0 <= z < 1``.

The refinement equation at each of the 3 entries of ``v(y)`` uses only ``phi(z)``, ``phi(z + 1)`` and ``phi(z + 2)``, so
it reads ``v(y) = A_t*v(z)``, with 1 of 2 constant 3x3 matrices:

    ``A_0 = [[h0, 0, 0], [h2, h1, h0], [0, h3, h2]]`` and ``A_1 = [[h1, h0, 0], [h3, h2, h1], [0, 0, h3]]``.

The binary digits of ``y`` give 1 matrix each. A float64 has finitely many digits, so after the last one ``z`` is
exactly 0, and ``v(0) = (0, phi(1), phi(2))`` is known.

The value of ``phi`` at a float64 is therefore a finite product of matrices, with rounding errors only.

References:
    - Daubechies, I. (1988). Orthonormal bases of compactly supported wavelets. Communications on Pure and Applied
      Mathematics 41(7), 909-996. https://doi.org/10.1002/cpa.3160410705
    - Daubechies, I. and Lagarias, J. C. (1992). Two-scale difference equations II. Local regularity, infinite products
      of matrices and fractals. SIAM Journal on Mathematical Analysis 23(4), 1031-1079, for the matrix products.
      https://doi.org/10.1137/0523059
"""

import math

import numba

_SQRT_3 = math.sqrt(3.0)
# These are the coefficients h0, h1, h2 and h3 of the refinement equation.
_H0 = (1.0 + _SQRT_3) / 4.0
_H1 = (3.0 + _SQRT_3) / 4.0
_H2 = (3.0 - _SQRT_3) / 4.0
_H3 = (1.0 - _SQRT_3) / 4.0
_PHI_AT_1 = (1.0 + _SQRT_3) / 2.0
_PHI_AT_2 = (1.0 - _SQRT_3) / 2.0


@numba.njit
def daubechies_d4_scaling_function(x: float) -> float:
    """Return the Daubechies D4 scaling function ``phi(x)``, with an absolute error below 2e-14; NaN for NaN.

    ``phi`` rises from 0 at 0 to its peak ``(1 + sqrt(3))/2`` at 1, falls to ``(1 - sqrt(3))/2`` at 2, and is 0 outside
    ``(0, 3)``. It is continuous but rough.

    The cost grows with the number of binary digits of ``x`` after the point: at most 53 passes of a loop for ``x`` of
    at least 1/2, and more for a smaller ``x``.
    """
    if math.isnan(x):
        return x
    elif not 0.0 < x < 3.0:
        return 0.0
    else:
        # phi(x) is the entry k = floor(x) of v(y), with y the fractional part of x. The row vector w starts as the unit
        # vector of that entry.
        k = int(x)
        y = x - k
        w0 = 1.0 if k == 0 else 0.0
        w1 = 1.0 if k == 1 else 0.0
        w2 = 1.0 if k == 2 else 0.0
        # Each pass multiplies w by the matrix of the next digit of y, so that phi(x) = w*v(y) holds before and after
        # every pass. Doubling y and subtracting 1 are exact in float64.
        while y > 0.0:
            y *= 2.0
            if y < 1.0:
                w0, w1, w2 = w0 * _H0 + w1 * _H2, w1 * _H1 + w2 * _H3, w1 * _H0 + w2 * _H2
            else:
                y -= 1.0
                w0, w1, w2 = w0 * _H1 + w1 * _H3, w0 * _H0 + w1 * _H2, w1 * _H1 + w2 * _H3
        # y is 0, and v(0) = (0, phi(1), phi(2))
        return w1 * _PHI_AT_1 + w2 * _PHI_AT_2


@numba.njit
def daubechies_d4_wavelet(x: float) -> float:
    """Return the Daubechies D4 wavelet ``psi(x)``, with an absolute error below 3e-14; NaN for NaN.

    ``psi`` falls from 0 at 0 to ``(1 - sqrt(3))/2`` at 1, rises to its peak ``sqrt(3)`` at 3/2, falls to
    ``-(1 + sqrt(3))/2`` at 2, and is 0 outside ``(0, 3)``. It is as rough as the scaling function. Other sources shift
    ``psi`` by an integer or flip its sign.

    The cost is that of up to 3 loops of `daubechies_d4_scaling_function`, because at most 3 of the 4 arguments of
    ``phi`` lie inside ``(0, 3)``.
    """
    # each argument y - k of phi, for k = 0 to 3, is exact in float64 where it is positive, and phi is 0 where it is not
    # positive
    y = 2.0 * x
    return (
        _H3 * daubechies_d4_scaling_function(y)
        - _H2 * daubechies_d4_scaling_function(y - 1.0)
        + _H1 * daubechies_d4_scaling_function(y - 2.0)
        - _H0 * daubechies_d4_scaling_function(y - 3.0)
    )
