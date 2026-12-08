"""The log-densities of the distributions of `sunnbear._core.utils.math_functions.distributions`, in mpmath.

`MPMATH_LOG_DENSITIES` maps the prefix of each distribution's functions, such as ``gamma`` of `gamma_log_density`, to
its ``log p(y, *shape)``, in the same form as the distribution's module: at scale 1 and without the normalizing
constant that the module leaves out. The tests of the distributions and of the density formulas take it as their
reference.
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


MPMATH_LOG_DENSITIES = {
    "normal": lambda y: -y * y / 2,
    "students_t": lambda y, nu: -(nu + 1) / 2 * mpmath.log(1 + y * y / nu),
    "cauchy": lambda y: -mpmath.log(1 + y * y),
    "logistic": lambda y: -y - 2 * mpmath.log(1 + mpmath.exp(-y)),
    "laplace": lambda y: -abs(y),
    "gumbel": lambda y: -y - mpmath.exp(-y),
    "generalized_normal": lambda y, beta: -(abs(y) ** beta),
    "skew_normal": lambda y, alpha: -y * y / 2 + mpmath.log(mpmath.ncdf(alpha * y)),
    "exponentially_modified_gaussian": lambda y, lambda_: (
        lambda_ * lambda_ / 2 - lambda_ * y + mpmath.log(mpmath.ncdf(y - lambda_))
    ),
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
    "beta": lambda y, alpha, beta: (alpha - 1) * mpmath.log(y) + (beta - 1) * mpmath.log(1 - y),
    "von_mises": lambda y, kappa: kappa * (mpmath.cos(y) - 1),
    "logit_normal": lambda y, mu, sigma: (
        -((mpmath.log(y / (1 - y)) - mu) ** 2) / (2 * sigma**2) - mpmath.log(y) - mpmath.log(1 - y)
    ),
    "irwin_hall": _irwin_hall_log_density,
    "wrapped_cauchy": lambda y, gamma: -mpmath.log(mpmath.sinh(gamma / 2) ** 2 + mpmath.sin(y / 2) ** 2),
}
