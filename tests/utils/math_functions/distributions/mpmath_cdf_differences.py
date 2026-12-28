"""This module holds each distribution's CDF difference ``F(y) - F(r)`` in mpmath, from the tail on the side of r.

Each function takes ``(r, y, *shape)`` as mpmath numbers, with the distribution at scale 1, as in its module in
`sunnbear._core.utils.math_functions.distributions`. It subtracts 2 tail probabilities on the side of ``r``:
of ``F`` where ``F(r) <= 1/2``, and of ``1 - F`` otherwise. The precision that the caller sets with `mpmath.workdps`
then suffices also where ``F(r)`` is close to 1: far in the upper tail, 2 values of ``F`` would cancel to 0. A
distribution with a bounded support takes ``y`` also past an end of it, where ``F`` is 0 or 1.

`MPMATH_CDFS_AND_COMPLEMENTS` holds, per distribution with half-line support, its CDF and the CDF's complement, from
which `_make_cdf_difference_from_tails` builds the CDF difference; each takes ``(y, *shape)``.
"""

import math

import mpmath

from .helpers import capped_exp_of_minus_y


def _normal_cdf_difference(r, y):
    """Return ``Phi(y) - Phi(r)``."""
    if r >= 0:
        return mpmath.ncdf(-r) - mpmath.ncdf(-y)
    else:
        return mpmath.ncdf(y) - mpmath.ncdf(r)


def _symmetric_cdf_difference(cdf, r, y):
    """Return ``F(y) - F(r)`` of a distribution symmetric about 0, from its CDF ``cdf``.

    The difference uses the tail on the side of ``r``: ``F`` where ``r < 0``, and ``1 - F(t) = F(-t)`` otherwise.
    """
    if r >= 0:
        return cdf(-r) - cdf(-y)
    else:
        return cdf(y) - cdf(r)


def _students_t_cdf_difference(r, y, nu):
    """Return ``F(y) - F(r)`` of Student's t distribution with `nu` degrees of freedom."""

    def cdf(t):
        probability_beyond_abs_t = mpmath.betainc(nu / 2, mpmath.mpf(1) / 2, 0, nu / (nu + t * t), regularized=True) / 2
        if t <= 0:
            return probability_beyond_abs_t
        else:
            return 1 - probability_beyond_abs_t

    return _symmetric_cdf_difference(cdf, r, y)


def _cauchy_cdf_difference(r, y):
    """Return ``F(y) - F(r)`` of the standard Cauchy distribution."""
    return _symmetric_cdf_difference(lambda t: mpmath.mpf(1) / 2 + mpmath.atan(t) / mpmath.pi, r, y)


def _logistic_cdf_difference(r, y):
    """Return ``F(y) - F(r)`` of the standard logistic distribution."""
    return _symmetric_cdf_difference(lambda t: 1 / (1 + mpmath.exp(-t)), r, y)


def _laplace_cdf_difference(r, y):
    """Return ``F(y) - F(r)`` of the standard Laplace distribution."""

    def cdf(t):
        if t <= 0:
            return mpmath.exp(t) / 2
        else:
            return 1 - mpmath.exp(-t) / 2

    return _symmetric_cdf_difference(cdf, r, y)


def _gumbel_cdf_difference(r, y):
    """Return ``F(y) - F(r)`` of the standard Gumbel distribution, ``F(t) = exp(-e^-t)``."""
    exp_of_minus_r, exp_of_minus_y = capped_exp_of_minus_y(r), capped_exp_of_minus_y(y)
    if mpmath.exp(-exp_of_minus_r) <= 0.5:
        return mpmath.exp(-exp_of_minus_y) - mpmath.exp(-exp_of_minus_r)
    else:
        return mpmath.expm1(-exp_of_minus_y) - mpmath.expm1(-exp_of_minus_r)


def _generalized_normal_cdf_difference(r, y, beta):
    """Return ``F(y) - F(r)`` of the generalized normal distribution with exponent `beta`."""

    def cdf(t):
        probability_beyond_abs_t = mpmath.gammainc(1 / beta, abs(t) ** beta, mpmath.inf, regularized=True) / 2
        if t <= 0:
            return probability_beyond_abs_t
        else:
            return 1 - probability_beyond_abs_t

    return _symmetric_cdf_difference(cdf, r, y)


def _skew_normal_cdf_difference(r, y, alpha):
    """Return ``F(y) - F(r)`` of the skew normal distribution with skewness ``alpha >= 0``.

    Right of 0, ``1 - F(t) = 1 - Phi(t) + 2*T(t, alpha)``, with Owen's T function ``T`` as its defining integral. Left
    of 0, ``F(t)`` comes from the integral of positive terms that the docstring of `skew_normal_distribution` gives,
    because ``Phi(t) - 2*T(t, alpha)`` cancels by up to several hundred digits there.
    """
    a = 1 + alpha * alpha

    def cdf(t):
        if t < 0:
            z = mpmath.sqrt(a) * abs(t)
            scale = alpha / mpmath.sqrt(a)

            def integrand(s):
                position = scale * (z + s)
                return mpmath.exp(-z * s - s * s / 2) * mpmath.ncdf(-position) / mpmath.npdf(position)

            breakpoints = [0] + [mpmath.mpf(j) / z for j in (1, 4, 16, 64)] + [mpmath.inf]
            return mpmath.exp(-a * t * t / 2) / (mpmath.pi * mpmath.sqrt(a)) * mpmath.quad(integrand, breakpoints)
        else:
            return 1 - cdf_complement(t)

    def cdf_complement(t):
        if t < 0:
            return 1 - cdf(t)
        else:
            # mpmath's quadrature of the whole integrand over [0, alpha] in 1 piece loses digits as t grows, because
            # the integral is of the order of exp(-t^2/2) and the integrand peaks at 0 in a band about 1/t wide.
            #
            # The factor exp(-t^2/2) therefore stays outside the integral, and breakpoints at multiples of 1/t split
            # the peak from the rest.
            breakpoints = [0] + [j / t for j in (1, 4, 16, 64) if t > 0 and j / t < alpha] + [alpha]
            integral = mpmath.quad(lambda x: mpmath.exp(-t * t * x * x / 2) / (1 + x * x), breakpoints)
            return mpmath.ncdf(-t) + mpmath.exp(-t * t / 2) * integral / mpmath.pi

    # F(r) <= F(0) <= 1/2 for r < 0
    if r < 0:
        return cdf(y) - cdf(r)
    else:
        return cdf_complement(r) - cdf_complement(y)


def _exponentially_modified_gaussian_cdf_difference(r, y, lambda_):
    """Return ``F(y) - F(r)`` of the EMG distribution with rate `lambda_`, ``F(t) = Phi(t) - exp(lambda^2/2 -
    lambda*t)*Phi(t - lambda)``; the 2 terms cancel by at most a few digits."""

    def normal_cdf_minus_cdf(t):
        return mpmath.exp(lambda_ * lambda_ / 2 - lambda_ * t) * mpmath.ncdf(t - lambda_)

    cdf_r = mpmath.ncdf(r) - normal_cdf_minus_cdf(r)
    if cdf_r <= 0.5:
        return mpmath.ncdf(y) - normal_cdf_minus_cdf(y) - cdf_r
    else:
        return mpmath.ncdf(-r) + normal_cdf_minus_cdf(r) - mpmath.ncdf(-y) - normal_cdf_minus_cdf(y)


def _generalized_extreme_value_cdf_difference(r, y, xi):
    """Return ``F(y) - F(r)`` of the generalized extreme value distribution, ``F(z) = exp(-t(z))``."""

    def t(z):
        """Return ``t(z) = (1 + xi*z)^(-1/xi)``; past an end of the support, it is infinite or 0, so ``F`` is 0 or 1."""
        if xi == 0:
            return capped_exp_of_minus_y(z)
        elif 1 + xi * z > 0:
            return (1 + xi * z) ** (-1 / mpmath.mpf(xi))
        elif xi > 0:
            return mpmath.inf
        else:
            return mpmath.mpf(0)

    return _tail_difference(lambda z: mpmath.exp(-t(z)), lambda z: -mpmath.expm1(-t(z)), r, y)


def _inverse_gaussian_cdf(y, lambda_):
    """Return ``F(y) = Phi(z1) + exp(2*lambda)*Phi(-z2)`` of the inverse Gaussian distribution with mean 1."""
    sqrt_lambda_over_y = mpmath.sqrt(lambda_ / y)
    return mpmath.ncdf(sqrt_lambda_over_y * (y - 1)) + mpmath.exp(2 * lambda_) * mpmath.ncdf(
        -sqrt_lambda_over_y * (y + 1)
    )


def _inverse_gaussian_cdf_complement(y, lambda_):
    """Return ``1 - F(y) = Phi(-z1) - exp(2*lambda)*Phi(-z2)``, whose 2 terms cancel in the upper tail.

    The cancellation loses about 3 digits at ``y = 1000`` and ``lambda = 0.03``, so the caller sets a precision with
    `mpmath.workdps` that leaves room for them.
    """
    sqrt_lambda_over_y = mpmath.sqrt(lambda_ / y)
    return mpmath.ncdf(-sqrt_lambda_over_y * (y - 1)) - mpmath.exp(2 * lambda_) * mpmath.ncdf(
        -sqrt_lambda_over_y * (y + 1)
    )


# MPMATH_CDFS_AND_COMPLEMENTS maps each distribution with half-line support, by its prefix, to its CDF and the CDF's
# complement.
MPMATH_CDFS_AND_COMPLEMENTS = {
    "gamma": (
        lambda y, k: mpmath.gammainc(k, 0, y, regularized=True),
        lambda y, k: mpmath.gammainc(k, y, mpmath.inf, regularized=True),
    ),
    "chi_squared": (
        lambda y, nu: mpmath.gammainc(nu / 2, 0, y / 2, regularized=True),
        lambda y, nu: mpmath.gammainc(nu / 2, y / 2, mpmath.inf, regularized=True),
    ),
    "log_normal": (
        lambda y, sigma: mpmath.ncdf(mpmath.log(y) / sigma),
        lambda y, sigma: mpmath.ncdf(-mpmath.log(y) / sigma),
    ),
    "weibull": (lambda y, k: -mpmath.expm1(-(y**k)), lambda y, k: mpmath.exp(-(y**k))),
    "f_distribution": (
        lambda y, nu1, nu2: mpmath.betainc(nu1 / 2, nu2 / 2, 0, nu1 * y / (nu1 * y + nu2), regularized=True),
        lambda y, nu1, nu2: mpmath.betainc(nu2 / 2, nu1 / 2, 0, nu2 / (nu1 * y + nu2), regularized=True),
    ),
    "inverse_gaussian": (_inverse_gaussian_cdf, _inverse_gaussian_cdf_complement),
    "inverse_gamma": (
        lambda y, alpha: mpmath.gammainc(alpha, 1 / y, mpmath.inf, regularized=True),
        lambda y, alpha: mpmath.gammainc(alpha, 0, 1 / y, regularized=True),
    ),
    "log_logistic": (lambda y, beta: 1 / (1 + y ** (-beta)), lambda y, beta: 1 / (1 + y**beta)),
    "chi": (
        lambda y, k: mpmath.gammainc(k / 2, 0, y * y / 2, regularized=True),
        lambda y, k: mpmath.gammainc(k / 2, y * y / 2, mpmath.inf, regularized=True),
    ),
    "burr_xii": (
        lambda y, beta, k: -mpmath.expm1(-k * mpmath.log1p(y**beta)),
        lambda y, beta, k: (1 + y**beta) ** (-k),
    ),
}


def _make_cdf_difference_from_tails(prefix):
    """Return the CDF difference ``(r, y, *shape) -> F(y) - F(r)`` of 1 distribution of `MPMATH_CDFS_AND_COMPLEMENTS`.

    `prefix` names the distribution.
    """
    cdf, cdf_complement = MPMATH_CDFS_AND_COMPLEMENTS[prefix]

    def cdf_difference(r, y, *shape):
        """Return ``F(y) - F(r)`` from the tail probabilities on the side of ``r``, as the module docstring says."""
        if cdf(r, *shape) <= 0.5:
            return cdf(y, *shape) - cdf(r, *shape)
        else:
            return cdf_complement(r, *shape) - cdf_complement(y, *shape)

    return cdf_difference


def _tail_difference(cdf, cdf_complement, r, y):
    """Return ``F(y) - F(r)`` from the tail on the side of ``r``, given the CDF `cdf` and its `cdf_complement`."""
    if cdf(r) <= 0.5:
        return cdf(y) - cdf(r)
    else:
        return cdf_complement(r) - cdf_complement(y)


def _beta_cdf_difference(r, y, alpha, beta):
    """Return ``F(y) - F(r)`` of the beta distribution."""
    return _tail_difference(
        lambda t: mpmath.betainc(alpha, beta, 0, min(max(t, 0), 1), regularized=True),
        lambda t: mpmath.betainc(beta, alpha, 0, min(max(1 - t, 0), 1), regularized=True),
        r,
        y,
    )


def mpmath_von_mises_cdf_at_or_below_mode(x, kappa):
    """Return the von Mises CDF at ``-pi <= x <= 0`` in mpmath.

    The CDF is the density at ``x`` times the integral of the density's ratio to that value. The integral runs over the
    distance ``u`` below ``x``. It is split at a sequence of values of ``u``, each twice the one before, because the
    ratio falls to 0 within a short distance at a large concentration.
    """
    kappa_mp, x_mp = mpmath.mpf(kappa), mpmath.mpf(x)
    exponent_fall_rate = max(math.sqrt(kappa), kappa * abs(math.sin(x)), 1.0)
    distance_to_lower_end = mpmath.pi + x_mp
    distances = [
        mpmath.mpf(2.0**j / exponent_fall_rate)
        for j in range(-2, 14)
        if 2.0**j / exponent_fall_rate < float(distance_to_lower_end)
    ]
    ratio_integral = mpmath.quad(
        lambda u: mpmath.exp(kappa_mp * (mpmath.cos(x_mp - u) - mpmath.cos(x_mp))),
        [mpmath.mpf(0), *distances, distance_to_lower_end],
        maxdegree=10,
    )
    ratio_to_mode_integral = 2 * mpmath.pi * mpmath.besseli(0, kappa_mp) * mpmath.exp(-kappa_mp)
    return mpmath.exp(kappa_mp * (mpmath.cos(x_mp) - 1)) * ratio_integral / ratio_to_mode_integral


def _von_mises_cdf(t, kappa):
    """Return the von Mises CDF at ``t`` clipped to ``[-pi, pi]``, from `mpmath_von_mises_cdf_at_or_below_mode` and the
    density's symmetry."""
    t = min(max(t, -mpmath.pi), mpmath.pi)
    if t <= 0:
        return mpmath_von_mises_cdf_at_or_below_mode(t, kappa)
    else:
        return 1 - mpmath_von_mises_cdf_at_or_below_mode(-t, kappa)


def _von_mises_cdf_difference(r, y, kappa):
    """Return ``F(y) - F(r)`` of the von Mises distribution, with the CDF's complement from the symmetry
    ``1 - F(t) = F(-t)``."""
    return _tail_difference(lambda t: _von_mises_cdf(t, kappa), lambda t: _von_mises_cdf(-t, kappa), r, y)


def _logit_normal_cdf_difference(r, y, mu, sigma):
    """Return ``F(y) - F(r)`` of the logit-normal distribution, from the normal CDF of ``(logit(y) - mu)/sigma``."""

    def z(t):
        return (mpmath.log(t) - mpmath.log(1 - t) - mu) / sigma

    def cdf(t):
        if t <= 0:
            return 0
        elif t >= 1:
            return 1
        else:
            return mpmath.ncdf(z(t))

    def cdf_complement(t):
        if t <= 0:
            return 1
        elif t >= 1:
            return 0
        else:
            return mpmath.ncdf(-z(t))

    return _tail_difference(cdf, cdf_complement, r, y)


def _irwin_hall_cdf(t, n):
    """Return the Irwin-Hall CDF at ``t`` by its textbook sum, whose terms reach about ``e^n`` and cancel, so the
    caller's precision must cover the digits that the cancellation loses."""
    t = min(max(t, 0), n)
    return sum((-1) ** k * mpmath.binomial(n, k) * (t - k) ** n for k in range(int(mpmath.floor(t)) + 1)) / (
        mpmath.factorial(n)
    )


def _irwin_hall_cdf_difference(r, y, n):
    """Return ``F(y) - F(r)`` of the Irwin-Hall distribution, with the CDF's complement from the symmetry
    ``1 - F(t) = F(n - t)``.

    The function adds ``n/2`` digits to the caller's precision, because the cancellation of the textbook sum loses about
    that many.
    """
    with mpmath.workdps(mpmath.mp.dps + n // 2):
        return +_tail_difference(lambda t: _irwin_hall_cdf(t, n), lambda t: _irwin_hall_cdf(n - t, n), r, y)


def _wrapped_cauchy_cdf(t, gamma):
    """Return the wrapped Cauchy CDF at ``t`` clipped to ``[-pi, pi]``, from its closed form."""
    t = min(max(t, -mpmath.pi), mpmath.pi)
    return mpmath.mpf(1) / 2 + mpmath.atan(mpmath.tan(t / 2) / mpmath.tanh(gamma / 2)) / mpmath.pi


def _wrapped_cauchy_cdf_difference(r, y, gamma):
    """Return ``F(y) - F(r)`` of the wrapped Cauchy distribution, with the CDF's complement from the symmetry
    ``1 - F(t) = F(-t)``."""
    return _tail_difference(lambda t: _wrapped_cauchy_cdf(t, gamma), lambda t: _wrapped_cauchy_cdf(-t, gamma), r, y)


# MPMATH_CDF_DIFFERENCES maps a distribution's prefix, as in its module's function names, to its CDF difference.
MPMATH_CDF_DIFFERENCES = {
    "normal": _normal_cdf_difference,
    "students_t": _students_t_cdf_difference,
    "cauchy": _cauchy_cdf_difference,
    "logistic": _logistic_cdf_difference,
    "laplace": _laplace_cdf_difference,
    "gumbel": _gumbel_cdf_difference,
    "generalized_normal": _generalized_normal_cdf_difference,
    "skew_normal": _skew_normal_cdf_difference,
    "exponentially_modified_gaussian": _exponentially_modified_gaussian_cdf_difference,
    "generalized_extreme_value": _generalized_extreme_value_cdf_difference,
    **{prefix: _make_cdf_difference_from_tails(prefix) for prefix in MPMATH_CDFS_AND_COMPLEMENTS},
    "beta": _beta_cdf_difference,
    "von_mises": _von_mises_cdf_difference,
    "logit_normal": _logit_normal_cdf_difference,
    "irwin_hall": _irwin_hall_cdf_difference,
    "wrapped_cauchy": _wrapped_cauchy_cdf_difference,
}
