"""This module holds the mpmath log-densities of the distributions in `math_functions.distributions`.

`MPMATH_LOG_DENSITIES` maps the prefix of each distribution's functions, such as ``gamma`` of `gamma_log_density`, to
its ``log p(y, *shape)``, in the same form as the distribution's module: at scale 1 and without the normalizing
constant that the module leaves out. The tests of the distributions and of the density formulas take it as their
reference.

`MPMATH_LOG_NORMALIZING_CONSTANTS` maps the prefix of each distribution whose module has a
``<prefix>_log_normalized_density`` to the logarithm of the constant that turns ``p`` into the normalized density.
"""

import mpmath


def _irwin_hall_log_density(y, n):
    """Return ``log M_n(y)`` of the Irwin-Hall density, from its sum of powers, or minus infinity outside ``(0, n)``."""
    n = int(n)
    if y <= 0 or y >= n:
        return mpmath.mpf("-inf")
    else:
        total = sum((-1) ** k * mpmath.binomial(n, k) * (y - k) ** (n - 1) for k in range(int(mpmath.floor(y)) + 1))
        return mpmath.log(total / mpmath.factorial(n - 1))


def inner_exp_of_double_exponential(y):
    """Return ``e^-y`` for a double exponential ``exp(-e^-y)``, with `y` raised to -1000 where it is lower.

    Far in the left tail, mpmath has no room for the exponent of ``exp(-e^-y)``. At ``y = -1000``, the double
    exponential is about ``10^(-10^434)`` already, so the raised `y` changes no digit of a difference.
    """
    return mpmath.exp(-max(y, -1000))


def _generalized_extreme_value_log_density(y, xi):
    """Return ``log p(y)`` of the generalized extreme value density, or minus infinity outside its support."""
    if xi == 0:
        return -y - inner_exp_of_double_exponential(y)
    elif 1 + xi * y <= 0:
        return mpmath.mpf("-inf")
    else:
        t = (1 + xi * y) ** (-1 / mpmath.mpf(xi))
        return (xi + 1) * mpmath.log(t) - t


MPMATH_LOG_DENSITIES = {
    "normal": lambda y: -y * y / 2,
    "students_t": lambda y, nu: -(nu + 1) / 2 * mpmath.log(1 + y * y / nu),
    "cauchy": lambda y: -mpmath.log(1 + y * y),
    "logistic": lambda y: -y - 2 * mpmath.log(1 + mpmath.exp(-y)),
    "laplace": lambda y: -abs(y),
    "gumbel": lambda y: -y - inner_exp_of_double_exponential(y),
    "generalized_normal": lambda y, beta: -(abs(y) ** beta),
    "skew_normal": lambda y, alpha: -y * y / 2 + mpmath.log(mpmath.ncdf(alpha * y)),
    "exponentially_modified_gaussian": lambda y, lambda_: (
        lambda_ * lambda_ / 2 - lambda_ * y + mpmath.log(mpmath.ncdf(y - lambda_))
    ),
    "generalized_extreme_value": _generalized_extreme_value_log_density,
    "gamma": lambda y, k: (k - 1) * mpmath.log(y) - y,
    "chi_squared": lambda y, nu: (nu / 2 - 1) * mpmath.log(y) - y / 2,
    "log_normal": lambda y, sigma: -(mpmath.log(y) ** 2) / (2 * sigma**2) - mpmath.log(y),
    "weibull": lambda y, k: (k - 1) * mpmath.log(y) - y**k,
    "f_distribution": lambda y, nu1, nu2: (
        (nu1 / 2 - 1) * mpmath.log(y) - (nu1 + nu2) / 2 * mpmath.log(1 + nu1 * y / nu2)
    ),
    "inverse_gaussian": lambda y, lambda_: -1.5 * mpmath.log(y) - lambda_ * (y - 1) ** 2 / (2 * y),
    "inverse_gamma": lambda y, alpha: -(alpha + 1) * mpmath.log(y) - 1 / y,
    "log_logistic": lambda y, beta: (beta - 1) * mpmath.log(y) - 2 * mpmath.log(1 + y**beta),
    "chi": lambda y, k: (k - 1) * mpmath.log(y) - y * y / 2,
    "burr_xii": lambda y, beta, k: (beta - 1) * mpmath.log(y) - (k + 1) * mpmath.log(1 + y**beta),
    "beta": lambda y, alpha, beta: (alpha - 1) * mpmath.log(y) + (beta - 1) * mpmath.log(1 - y),
    "von_mises": lambda y, kappa: kappa * (mpmath.cos(y) - 1),
    "logit_normal": lambda y, mu, sigma: (
        -((mpmath.log(y / (1 - y)) - mu) ** 2) / (2 * sigma**2) - mpmath.log(y) - mpmath.log(1 - y)
    ),
    "irwin_hall": _irwin_hall_log_density,
    "wrapped_cauchy": lambda y, gamma: -mpmath.log(mpmath.sinh(gamma / 2) ** 2 + mpmath.sin(y / 2) ** 2),
}

MPMATH_LOG_NORMALIZING_CONSTANTS = {
    "normal": lambda: -mpmath.log(2 * mpmath.pi) / 2,
    "students_t": lambda nu: mpmath.loggamma((nu + 1) / 2) - mpmath.loggamma(nu / 2) - mpmath.log(nu * mpmath.pi) / 2,
    "cauchy": lambda: -mpmath.log(mpmath.pi),
    "laplace": lambda: -mpmath.log(2),
    "generalized_normal": lambda beta: mpmath.log(beta / 2) - mpmath.loggamma(1 / beta),
    "skew_normal": lambda alpha: mpmath.log(2 / mpmath.sqrt(2 * mpmath.pi)),
    "exponentially_modified_gaussian": mpmath.log,
    "gamma": lambda k: -mpmath.loggamma(k),
    "chi_squared": lambda nu: -nu / 2 * mpmath.log(2) - mpmath.loggamma(nu / 2),
    "log_normal": lambda sigma: -mpmath.log(sigma * mpmath.sqrt(2 * mpmath.pi)),
    "weibull": mpmath.log,
    "f_distribution": lambda nu1, nu2: nu1 / 2 * mpmath.log(nu1 / nu2) - mpmath.log(mpmath.beta(nu1 / 2, nu2 / 2)),
    "inverse_gaussian": lambda lambda_: mpmath.log(lambda_ / (2 * mpmath.pi)) / 2,
    "inverse_gamma": lambda alpha: -mpmath.loggamma(alpha),
    "log_logistic": mpmath.log,
    "chi": lambda k: -(k / 2 - 1) * mpmath.log(2) - mpmath.loggamma(k / 2),
    "burr_xii": lambda beta, k: mpmath.log(beta * k),
    "beta": lambda alpha, beta: -mpmath.log(mpmath.beta(alpha, beta)),
    "von_mises": lambda kappa: kappa - mpmath.log(2 * mpmath.pi * mpmath.besseli(0, kappa)),
    "logit_normal": lambda mu, sigma: -mpmath.log(sigma * mpmath.sqrt(2 * mpmath.pi)),
    "wrapped_cauchy": lambda gamma: mpmath.log(mpmath.sinh(gamma) / (4 * mpmath.pi)),
}
