"""This module holds the Euler polynomial ``E_n(u)`` of degree ``n``, divided by the height of its waves.

The module computes ``F_n(u) = E_n(u)*pi^(n+1)/(4*n!)``. On ``[0, 1]``, its Fourier series is, for ``n >= 1``::

    even n:  F_n(u) = (-1)^(n/2) * (sin(pi*u) + sin(3*pi*u)/3^(n+1) + sin(5*pi*u)/5^(n+1) + ...)
    odd n:   F_n(u) = (-1)^((n+1)/2) * (cos(pi*u) + cos(3*pi*u)/3^(n+1) + cos(5*pi*u)/5^(n+1) + ...)

The leading term has the amplitude 1, so ``F_n`` has waves of a height of about 1 for every degree. The waves continue
outside ``[0, 1]``, and reach further at a higher degree. Beyond them, ``|F_n(u)|`` grows as ``|u|^n``.

A sum of powers of ``u`` loses its precision at a high degree, because its large terms cancel. The module therefore
splits the u-axis into 3 regions.

The list below covers ``u >= 1/2`` and all of ``[0, 1]``; the symmetry ``F_n(1 - u) = (-1)^n*F_n(u)`` gives the values
further left.

- **The middle, ``0 <= u <= 1``.** The module sums the Taylor series about a root here: the root 1/2 for an odd ``n``,
  and the root 0 for an even ``n``.

  The derivative of ``F_n`` is ``pi*F_(n-1)``, so the coefficients of the series are values of ``F_(n-j)`` at the root.

  By the Fourier series above, each value for a degree ``n - j >= 1`` is 0 or, up to its sign, a value of the Dirichlet
  beta function if the root is 1/2, and of the Dirichlet lambda function if the root is 0::

      beta(s) = 1 - 1/3^s + 1/5^s - ...
      lambda(s) = 1 + 1/3^s + 1/5^s + ...

  With each sum over the odd ``j`` up to ``n``, and ``t = u - 1/2``, the 2 Taylor series are::

      odd n:   F_n(1/2 + t) = (-1)^((n-1)/2) * sum of (-1)^((j-1)/2)*beta(n-j+1)*(pi*t)^j/j!
      even n:  F_n(u) = (-1)^(n/2) * sum of (-1)^((j-1)/2)*lambda(n-j+1)*(pi*u)^j/j!  +  (pi/4)*(pi*u)^n/n!

- **Outside the middle.** Steps of 1 along u lead from the middle to any other ``u``::

      F_n(u + 1) = (pi/2)*(pi*u)^n/n! - F_n(u)

- **Far outside, where ``pi*t > 1.2*n + 5``.** The number of steps grows with ``u``, so the module
  sums the powers of ``t`` here, from the highest one down. With ``j = n, n - 2, n - 4, ...``::

      F_n(1/2 + t) = sum of (-1)^((n-j)/2)*beta(n-j+1)*(pi*t)^j/j!

  This is the Taylor series about 1/2 for any ``n``. Little cancels here, because each term is at most 0.86 times the
  term before it.

The series need ``beta(s)`` only at odd ``s``, and ``lambda(s)`` only at even ``s``.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF): §24.4(i), (ii) and (vii) for the step
of 1, the symmetry and the derivative (https://dlmf.nist.gov/24.4), and §24.8(i) for the Fourier series
(https://dlmf.nist.gov/24.8).
"""

import math

import numba

# These tuples hold the Dirichlet beta function at s = 1, 3, 5, ..., 33, and the Dirichlet lambda function at
# s = 2, 4, 6, ..., 32. So beta(s) has the index (s - 1)/2, and lambda(s) the index s/2 - 1.
#
# At every higher odd s, beta(s) rounds to 1.0 in float64, and at every higher even s, lambda(s) does.
_DIRICHLET_BETA_AT_ODD_S = (
    0.7853981633974483,
    0.9689461462593694,
    0.9961578280770881,
    0.9995545078905399,
    0.9999496841872201,
    0.9999943749738237,
    0.9999993735837719,
    0.9999999303408427,
    0.9999999922577821,
    0.9999999991396608,
    0.999999999904403,
    0.9999999999893779,
    0.9999999999988197,
    0.9999999999998689,
    0.9999999999999855,
    0.9999999999999983,
    0.9999999999999998,
)
_DIRICHLET_LAMBDA_AT_EVEN_S = (
    1.2337005501361697,
    1.0146780316041921,
    1.001447076640942,
    1.000155179025296,
    1.000017041363045,
    1.000001885848583,
    1.0000002092405191,
    1.0000000232371573,
    1.0000000025814375,
    1.0000000002868077,
    1.0000000000318667,
    1.0000000000035407,
    1.0000000000003935,
    1.0000000000000437,
    1.0000000000000049,
    1.0000000000000004,
)
_HIGHEST_TABULATED_S = 33
# The Taylor series about a root stops at this power. The distance to the root is at most 1/2, so each term is at most
# about ``(pi/2)^j/j!``, and beyond this power it is below 1e-20 times the first term.
_HIGHEST_POWER_ABOUT_ROOT = 23


@numba.njit
def scaled_euler_polynomial(u: float, offset_from_middle: float, n: int) -> float:
    """Return ``E_n(u)*pi^(n+1)/(4*n!)``, with ``E_n`` the Euler polynomial of degree ``n``.

    The error is at most about ``2e-16*(n + 4)*max(1, |result|)``. Next to the root 1/2 for an odd ``n``, and next to
    the roots 0 and 1 for an even ``n`` of at least 2, the error is at most about ``2e-16*(n + 4)*|result|``, and the
    result is exactly 0 at these roots.

    The accuracy is verified for ``n`` up to 513 and ``|u - 1/2|`` up to 2^30. In that range, a result too large for a
    float64 is infinite, with the right sign.

    The cost can grow as ``n^2``: the function takes up to about ``0.4*n`` steps of 1 along u, and each step takes ``n``
    multiplications.

    Args:
        u: The argument of the polynomial.
        offset_from_middle: ``u - 1/2``. It is a separate argument, because next to the root 1/2 of an odd ``n``, the
            result is only as precise as this offset, and a caller that computes ``u`` as a rounded difference loses
            that precision.
        n: The degree, an integer of at least 0.
    """
    # F_n(1/2 - t) is (-1)^n*F_n(1/2 + t), so the value right of the middle gives the one left of it
    t = abs(offset_from_middle)
    if offset_from_middle < 0.0 and n % 2 == 1:
        sign = -1.0
    else:
        sign = 1.0
    if math.pi * t > 1.2 * n + 5.0:
        return sign * _taylor_series_far_outside(math.pi * t, n)
    elif n % 2 == 0 and abs(u) <= 0.5:
        # next to the root at 0, only u itself has full precision
        value_at_abs_u = _taylor_series_in_middle(math.pi * abs(u), n)
        if u >= 0.0:
            return value_at_abs_u
        else:
            # for an even n, F_n(-u) equals F_n(u + 1), so subtracting it from F_n(u) + F_n(u + 1) gives F_n(u)
            return _sum_of_values_1_apart(u, n) - value_at_abs_u
    else:
        # the steps start in the middle, at an offset from 1/2 that lies between -1/2 and 1/2
        n_steps = round(t)
        t_in_middle = t - n_steps
        if n % 2 == 1:
            value = _taylor_series_in_middle(math.pi * t_in_middle, n)
        else:
            # for an even n, F_n has the same value at the same distance from its roots 0 and 1
            value = _taylor_series_in_middle(math.pi * (0.5 - abs(t_in_middle)), n)
        for i_step in range(n_steps):
            value = _sum_of_values_1_apart(t_in_middle + 0.5 + i_step, n) - value
        return sign * value


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _taylor_series_in_middle(y: float, n: int) -> float:
    """Return ``F_n`` at a distance of ``y/pi`` above its root, which is 1/2 for an odd ``n`` and 0 for an even ``n``.

    ``|y|`` is at most ``pi/2``.
    """
    # The coefficient of y^j/j! is F_(n-j) at the root, whose sign follows from its Fourier series:
    #
    # - for an odd n, n - j is even, and each sine of the series is 1 or -1 at 1/2, so the sign is (-1)^((n-j)/2);
    # - for an even n, n - j is odd, and each cosine of the series is 1 at 0, so the sign is (-1)^((n-j+1)/2).
    #
    # In both cases, the 1st term has the sign (-1)^(n//2), and the signs alternate from there.
    if (n // 2) % 2 == 0:
        signed_term = y
    else:
        signed_term = -y
    total = 0.0
    for j in range(1, min(n, _HIGHEST_POWER_ABOUT_ROOT) + 1, 2):
        total += _dirichlet_beta_or_lambda(n - j + 1) * signed_term
        signed_term *= -y * y / ((j + 1) * (j + 2))
    if n % 2 == 0:
        # for an even j below n, the coefficient is 0, because each sine in the Fourier series of F_(n-j) is 0 at the
        # root 0; for j = n, it is F_0, which is pi/4 everywhere
        total += 0.25 * math.pi * _power_over_factorial(y, n)
    return total


@numba.njit
def _taylor_series_far_outside(y: float, n: int) -> float:
    """Return ``F_n(1/2 + y/pi)`` for ``y > 1.2*n + 5``, from its Taylor series about 1/2."""
    # The coefficient of y^j/j! is F_(n-j) at 1/2. Its degree n - j is even, so its Fourier series gives it the sign
    # (-1)^((n-j)/2): the signs alternate, starting with a plus at j = n.
    #
    # The terms are summed relative to the first one, y^n/n!, so that an overflow gives an infinite result, not NaN.
    relative_sum = 0.0
    signed_relative_term = 1.0
    for j in range(n, -1, -2):
        relative_sum += _dirichlet_beta_or_lambda(n - j + 1) * signed_relative_term
        signed_relative_term *= -j * (j - 1) / (y * y)
    return relative_sum * _power_over_factorial(y, n)


@numba.njit
def _sum_of_values_1_apart(u: float, n: int) -> float:
    """Return ``F_n(u) + F_n(u + 1)``, which is ``(pi/2)*(pi*u)^n/n!``."""
    return 0.5 * math.pi * _power_over_factorial(math.pi * u, n)


@numba.njit
def _power_over_factorial(y: float, n: int) -> float:
    """Return ``y^n/n!``, as a product of ``n`` factors, because ``y^n`` and ``n!`` themselves can overflow."""
    value = 1.0
    for k in range(1, n + 1):
        value *= y / k
    return value


@numba.njit
def _dirichlet_beta_or_lambda(s: int) -> float:
    """Return the Dirichlet beta function at an odd ``s``, and the Dirichlet lambda function at an even ``s``."""
    if s > _HIGHEST_TABULATED_S:
        return 1.0
    elif s % 2 == 1:
        return _DIRICHLET_BETA_AT_ODD_S[s // 2]
    else:
        return _DIRICHLET_LAMBDA_AT_EVEN_S[s // 2 - 1]
