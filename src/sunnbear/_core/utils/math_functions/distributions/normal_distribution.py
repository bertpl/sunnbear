"""This module holds the standard normal distribution's density, log-density, CDF, log-CDF and quantile function.

The log-density functions use ``p(y) = exp(-y^2/2)``, the density without its normalizing constant ``1/sqrt(2*pi)``;
`normal_density` is the normalized density, and `normal_log_normalized_density` its logarithm. The CDF functions compute
the CDF, its logarithm, and quantities derived from them, such as the Mills ratio and the difference of 2 CDF values.

``Phi`` is the CDF and ``phi`` the density of the standard normal distribution. Far in the left tail, ``Phi(y)``
underflows long before its logarithm does, so the functions that return a logarithm compute ``Phi(y)`` as
``phi(y)*M(-y)``, with ``M(z) = (1 - Phi(z))/phi(z)`` the Mills ratio, and add the logarithms of the 2 factors.

`normal_quantile`, the inverse of ``Phi``, uses the rational approximations of the function ``ndtri`` of the Cephes Math
Library, in SciPy's translation into C++.
"""

# The function `normal_quantile` and its coefficients are ported from C++ code under the BSD 3-Clause license,
# © 2024 SciPy, itself translated from the Cephes Math Library, © Stephen L. Moshier; THIRD_PARTY_NOTICES.md holds that
# code's copyright and license notice.

import math

import numba

from sunnbear._core.utils.math_functions.special_functions.polynomials import (
    evaluate_monic_polynomial,
    evaluate_polynomial,
)

from .cdf_difference import (
    SupportType,
    density_ratio_integral,
    is_density_ratio_integral_accurate,
    make_cdf_difference,
)

_SQRT_HALF = math.sqrt(0.5)
_SQRT_PI = math.sqrt(math.pi)
_SQRT_HALF_PI = math.sqrt(0.5 * math.pi)
_INV_SQRT_2PI = 1.0 / math.sqrt(2.0 * math.pi)
_LOG_SQRT_2PI = 0.5 * math.log(2.0 * math.pi)
_SQRT_2PI = math.sqrt(2.0 * math.pi)

# Below this y, `normal_log_cdf` and `normal_log_cdf_ratio` compute Phi(y) as phi(y)*M(-y): Phi(-5) is about 3e-7, so
# above it the 2 functions lose no precision to Phi's own rounding.
_LOWEST_Y_OF_PLAIN_CDF = -5.0

# From this w = z/sqrt(2) on, `normal_mills_ratio` evaluates the continued fraction of erfc, because exp(w^2)*erfc(w)
# would underflow in erfc first; the fraction's `_N_CONTINUED_FRACTION_TERMS` terms give full precision from there.
_LOWEST_W_OF_CONTINUED_FRACTION = 4.0
_N_CONTINUED_FRACTION_TERMS = 80

# With q the smaller of p and 1 - p, `normal_quantile` uses its approximations of the tails for q up to exp(-2), and its
# approximation of the middle above that.
_HIGHEST_TAIL_PROBABILITY_OF_QUANTILE = 0.13533528323661269189
# In both tails, `normal_quantile` uses one approximation where t = sqrt(-2*log(q)) is below this value, and another
# where t is at or above it.
_HIGHEST_T_OF_NEAR_TAIL_OF_QUANTILE = 8.0

# fmt: off
# The coefficient tuples of `normal_quantile` hold each polynomial's coefficients from the highest power down. A tuple
# marked `monic` goes to `evaluate_monic_polynomial`, which evaluates a polynomial whose leading coefficient is 1, so
# the tuple omits that coefficient.
_QUANTILE_MIDDLE_NUMERATOR = (
    -5.99633501014107895267e1, 9.80010754185999661536e1, -5.66762857469070293439e1, 1.39312609387279679503e1,
    -1.23916583867381258016e0,
)
_QUANTILE_MIDDLE_DENOMINATOR = (  # monic
    1.95448858338141759834e0, 4.67627912898881538453e0, 8.63602421390890590575e1, -2.25462687854119370527e2,
    2.00260212380060660359e2, -8.20372256168333339912e1, 1.59056225126211695515e1, -1.18331621121330003142e0,
)
_QUANTILE_NEAR_TAIL_NUMERATOR = (
    4.05544892305962419923e0, 3.15251094599893866154e1, 5.71628192246421288162e1, 4.40805073893200834700e1,
    1.46849561928858024014e1, 2.18663306850790267539e0, -1.40256079171354495875e-1, -3.50424626827848203418e-2,
    -8.57456785154685413611e-4,
)
_QUANTILE_NEAR_TAIL_DENOMINATOR = (  # monic
    1.57799883256466749731e1, 4.53907635128879210584e1, 4.13172038254672030440e1, 1.50425385692907503408e1,
    2.50464946208309415979e0, -1.42182922854787788574e-1, -3.80806407691578277194e-2, -9.33259480895457427372e-4,
)
_QUANTILE_FAR_TAIL_NUMERATOR = (
    3.23774891776946035970e0, 6.91522889068984211695e0, 3.93881025292474443415e0, 1.33303460815807542389e0,
    2.01485389549179081538e-1, 1.23716634817820021358e-2, 3.01581553508235416007e-4, 2.65806974686737550832e-6,
    6.23974539184983293730e-9,
)
_QUANTILE_FAR_TAIL_DENOMINATOR = (  # monic
    6.02427039364742014255e0, 3.67983563856160859403e0, 1.37702099489081330271e0, 2.16236993594496635890e-1,
    1.34204006088543189037e-2, 3.28014464682127739104e-4, 2.89247864745380683936e-6, 6.79019408009981274425e-9,
)
# fmt: on


@numba.njit
def normal_log_density(y: float) -> float:
    """Return ``log p(y) = -y^2/2``."""
    return -0.5 * y * y


@numba.njit
def normal_log_density_ratio(offset: float, r: float) -> float:
    """Return ``log p(r + offset) - log p(r) = -offset*(2*r + offset)/2``, with full precision next to ``r``."""
    return -0.5 * offset * (2.0 * r + offset)


@numba.njit
def normal_log_density_derivative(y: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-y``."""
    return -y


@numba.njit
def normal_density(y: float) -> float:
    """Return the density of the standard normal distribution, ``phi(y) = exp(-y^2/2)/sqrt(2*pi)``."""
    return _INV_SQRT_2PI * math.exp(-0.5 * y * y)


@numba.njit
def normal_log_normalized_density(y: float) -> float:
    """Return ``log phi(y) = -y^2/2 - log(sqrt(2*pi))``, also where ``phi(y)`` itself underflows to 0."""
    return -0.5 * y * y - _LOG_SQRT_2PI


@numba.njit
def normal_cdf(y: float) -> float:
    """Return the CDF of the standard normal distribution, ``Phi(y) = erfc(-y/sqrt(2))/2``."""
    return 0.5 * math.erfc(-y * _SQRT_HALF)


@numba.njit
def normal_cdf_complement(y: float) -> float:
    """Return ``1 - Phi(y) = erfc(y/sqrt(2))/2``, with full precision also where it is small."""
    return 0.5 * math.erfc(y * _SQRT_HALF)


@numba.njit
def normal_quantile(p: float) -> float:
    """Return the inverse of the normal CDF, within 7 ulps: the ``y`` with ``Phi(y) = p``, for ``0 < p < 1``.

    The quantile function is odd about 1/2. For a `p` close to 1, rounding `p` to float64 loses digits of ``1 - p``. A
    caller that knows ``q = 1 - p`` more precisely calls ``-normal_quantile(q)``.
    """
    q = min(p, 1.0 - p)
    if q > _HIGHEST_TAIL_PROBABILITY_OF_QUANTILE:
        # In the middle, the quantile is sqrt(2*pi)*(v + v^3*P(v^2)/Q(v^2)), with P and Q the numerator and the
        # denominator of `ratio`.
        v = p - 0.5
        v_squared = v * v
        ratio = evaluate_polynomial(v_squared, _QUANTILE_MIDDLE_NUMERATOR) / evaluate_monic_polynomial(
            v_squared, _QUANTILE_MIDDLE_DENOMINATOR
        )
        return _SQRT_2PI * (v + v * (v_squared * ratio))
    else:
        # A tail: the quantile has the absolute value t - log(t)/t - z*P(z)/Q(z) and the sign of p - 1/2, with P and Q
        # the numerator and the denominator of `ratio`; both tails share 2 pairs of P and Q, and t selects the pair.
        t = math.sqrt(-2.0 * math.log(q))
        z = 1.0 / t
        if t < _HIGHEST_T_OF_NEAR_TAIL_OF_QUANTILE:
            ratio = evaluate_polynomial(z, _QUANTILE_NEAR_TAIL_NUMERATOR) / evaluate_monic_polynomial(
                z, _QUANTILE_NEAR_TAIL_DENOMINATOR
            )
        else:
            ratio = evaluate_polynomial(z, _QUANTILE_FAR_TAIL_NUMERATOR) / evaluate_monic_polynomial(
                z, _QUANTILE_FAR_TAIL_DENOMINATOR
            )
        abs_quantile = t - math.log(t) / t - z * ratio
        return math.copysign(abs_quantile, p - 0.5)


# `normal_cdf_difference(offset, r)` returns ``Phi(r + offset) - Phi(r)`` with full precision, also next to ``offset =
# 0``, as the module `cdf_difference` describes. For ``|r|`` above about 38, ``phi(r)`` underflows to 0, and so does the
# difference next to ``offset = 0``.
normal_cdf_difference = make_cdf_difference(
    support_type=SupportType.WHOLE_LINE,
    log_density_ratio=normal_log_density_ratio,
    log_density_derivative=normal_log_density_derivative,
    density=normal_density,
    cdf=normal_cdf,
    cdf_complement=normal_cdf_complement,
)


@numba.njit
def normal_mills_ratio(z: float) -> float:
    """Return the Mills ratio ``M(z) = (1 - Phi(z))/phi(z)`` for ``z >= 0``, also where ``1 - Phi(z)`` underflows.

    The ratio is ``sqrt(pi/2)*erfcx(w)`` at ``w = z/sqrt(2)``, with ``erfcx(w) = exp(w^2)*erfc(w)`` the scaled
    complementary error function: next to 0 computed as written, further out by the continued fraction of ``erfc``,
    evaluated backward.
    """
    w = z * _SQRT_HALF
    if w < _LOWEST_W_OF_CONTINUED_FRACTION:
        erfcx = math.exp(w * w) * math.erfc(w)
    else:
        t = w
        for n in range(_N_CONTINUED_FRACTION_TERMS, 0, -1):
            t = w + 0.5 * n / t
        erfcx = 1.0 / (_SQRT_PI * t)
    return _SQRT_HALF_PI * erfcx


@numba.njit
def normal_log_cdf(y: float) -> float:
    """Return ``log Phi(y)``, also far in the left tail, where ``Phi(y)`` itself underflows to 0.

    The function computes the logarithm in 1 of 3 ways:

    - for a positive ``y``, as ``log1p`` of minus the upper tail;
    - from `_LOWEST_Y_OF_PLAIN_CDF` up to 0, as the logarithm of `normal_cdf`;
    - below `_LOWEST_Y_OF_PLAIN_CDF`, from `normal_log_cdf_plus_half_square`, because ``Phi`` itself underflows below
      about -38.
    """
    if y > 0.0:
        return math.log1p(-normal_cdf_complement(y))
    elif y >= _LOWEST_Y_OF_PLAIN_CDF:
        return math.log(normal_cdf(y))
    else:
        return -0.5 * y * y + normal_log_cdf_plus_half_square(y)


@numba.njit
def normal_log_cdf_plus_half_square(y: float) -> float:
    """Return ``log Phi(y) + y^2/2`` for ``y <= 0``, computed as ``log M(-y) - log(sqrt(2*pi))``.

    A caller whose own terms hold ``-y^2/2`` uses it to cancel that term exactly, where ``y^2/2`` and ``log Phi(y)``
    are both large.
    """
    return math.log(normal_mills_ratio(-y)) - _LOG_SQRT_2PI


@numba.njit
def normal_log_cdf_derivative(y: float) -> float:
    """Return the derivative of ``log Phi`` at `y`, ``phi(y)/Phi(y)``, also where ``Phi(y)`` underflows.

    For a negative ``y`` the quotient is ``1/M(-y)``, which keeps full precision far in the left tail.
    """
    if y < 0.0:
        return 1.0 / normal_mills_ratio(-y)
    else:
        return normal_density(y) / normal_cdf(y)


@numba.njit
def normal_log_cdf_ratio(offset: float, r: float) -> float:
    """Return ``log(Phi(r + offset)/Phi(r))``, with full precision next to ``offset = 0``.

    The function computes the logarithm in 1 of 3 ways:

    - from ``r = _LOWEST_Y_OF_PLAIN_CDF`` on, as ``log1p`` of `normal_cdf_difference` over ``Phi(r)``, unless that
      argument lies below -1/2: there the 2 values differ by more than a factor 2, and their logarithms are subtracted;
    - below `_LOWEST_Y_OF_PLAIN_CDF`, with ``Phi(r) = phi(r)*M(-r)``, where `is_density_ratio_integral_accurate` holds:
      the ratio minus 1 is `density_ratio_integral`, the integral of ``phi(r + t)/phi(r)`` over ``t`` from 0 to
      ``offset``, divided by ``M(-r)``;
    - elsewhere below `_LOWEST_Y_OF_PLAIN_CDF`, as the difference of the 2 logarithms; those differ by about 1 or more.
      Where both arguments lie below `_LOWEST_Y_OF_PLAIN_CDF`, the difference of the logarithms of the 2 values of
      ``phi`` is written exactly, as ``-offset*(2*r + offset)/2``.
    """
    if r >= _LOWEST_Y_OF_PLAIN_CDF:
        relative_change = normal_cdf_difference(offset, r) / normal_cdf(r)
        if relative_change > -0.5:
            return math.log1p(relative_change)
        else:
            return normal_log_cdf(r + offset) - normal_log_cdf(r)
    elif is_density_ratio_integral_accurate(normal_log_density_derivative, offset, r, ()):
        return math.log1p(density_ratio_integral(normal_log_density_ratio, offset, r, ()) / normal_mills_ratio(-r))
    elif r + offset < _LOWEST_Y_OF_PLAIN_CDF:
        return normal_log_density_ratio(offset, r) + math.log(
            normal_mills_ratio(-(r + offset)) / normal_mills_ratio(-r)
        )
    else:
        return normal_log_cdf(r + offset) - normal_log_cdf(r)
