"""This module holds the data for comparing the named polynomials with mpmath."""

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_at_fractions_from_a_to_b

MPMATH_DIGITS = 50

# mpmath sums a series until the sum reaches the requested relative precision. Where a polynomial is exactly 0, as
# ``U_2(1/2)`` is, the sum never reaches that precision. With `zeroprec` set to this many bits, mpmath returns 0 for a
# sum whose terms cancel to less than ``2^-ZEROPREC_BITS`` times their size.
ZEROPREC_BITS = 1000


# ==================================================================================================
#  Polynomials on [-1, 1]
# ==================================================================================================
def chebyshev_first_kind_in_mpmath(x, c, n):
    """Return ``T_n(x) + c``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return mpmath.chebyt(int(n), mpmath.mpf(x), zeroprec=ZEROPREC_BITS) + mpmath.mpf(c)


def chebyshev_second_kind_in_mpmath(x, c, n):
    """Return ``U_n(x - c/n^2)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        u = mpmath.mpf(x) - mpmath.mpf(c) / int(n) ** 2
        return mpmath.chebyu(int(n), u, zeroprec=ZEROPREC_BITS)


def legendre_in_mpmath(x, c, n):
    """Return ``P_n(x - c/n^2)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        u = mpmath.mpf(x) - mpmath.mpf(c) / int(n) ** 2
        return mpmath.legendre(int(n), u, zeroprec=ZEROPREC_BITS)


def jacobi_in_mpmath(x, c, n, alpha, beta):
    """Return the Jacobi polynomial at ``x - c/n^2``, divided by its value at 1."""
    with mpmath.workdps(MPMATH_DIGITS):
        u = mpmath.mpf(x) - mpmath.mpf(c) / int(n) ** 2
        value = mpmath.jacobi(int(n), alpha, beta, u, zeroprec=ZEROPREC_BITS)
        return value / mpmath.jacobi(int(n), alpha, beta, 1)


def gegenbauer_in_mpmath(x, c, n, alpha):
    """Return the Gegenbauer polynomial at ``x - c/n^2``, divided by its value at 1, computed with `jacobi_in_mpmath`.

    The Jacobi polynomial with both parameters equal to ``alpha - 1/2`` is a multiple of the Gegenbauer polynomial, so
    dividing each polynomial by its value at 1 gives the same result.

    mpmath's Gegenbauer polynomial is 0 everywhere at ``alpha = 0``, so it cannot be divided by its value at 1.
    """
    return jacobi_in_mpmath(x, c, n, mpmath.mpf(alpha) - 0.5, mpmath.mpf(alpha) - 0.5)


def associated_legendre_in_mpmath(x, c, n, m, _d1, _d2):
    """Return ``N*P_l^m(u)`` with ``l = n + m``, ``u = (x - c)/(1 + abs(c))`` and the constant ``N`` of
    `AssociatedLegendrePolynomial`.

    The value is computed as mpmath's Gegenbauer polynomial times a power and a constant.

    The ``m``-th derivative of ``P_l`` is ``1*3*5*...*(2*m - 1)`` times the Gegenbauer polynomial of degree
    ``n = l - m`` with the parameter ``m + 1/2``.

    The function is odd for an odd ``n``, so the Gegenbauer polynomial is computed at ``abs(u)``. For a negative ``u``
    and a high degree, the terms of its series would cancel too strongly.
    """
    order, degree = int(m), int(m + n)
    with mpmath.workdps(MPMATH_DIGITS):
        u = (mpmath.mpf(x) - mpmath.mpf(c)) / (1 + abs(mpmath.mpf(c)))
        factorial_ratio = mpmath.factorial(degree - order) / mpmath.factorial(degree + order)
        factor = mpmath.sqrt((2 * degree + 1) * factorial_ratio / 2) * mpmath.fac2(2 * order - 1)
        gegenbauer = mpmath.gegenbauer(int(n), order + mpmath.mpf(0.5), abs(u), zeroprec=ZEROPREC_BITS)
        return mpmath.sign(u) * factor * (1 - u**2) ** (mpmath.mpf(order) / 2) * gegenbauer


# ==================================================================================================
#  Polynomials on a half-line or the whole line
# ==================================================================================================
def hermite_in_mpmath(x, c, n):
    """Return ``H_n(x - c)``, divided by the norm of ``H_n``, ``sqrt(2^n * n! * sqrt(pi))``."""
    with mpmath.workdps(MPMATH_DIGITS):
        norm = mpmath.sqrt(mpmath.mpf(2) ** int(n) * mpmath.factorial(int(n)) * mpmath.sqrt(mpmath.pi))
        return mpmath.hermite(int(n), mpmath.mpf(x) - mpmath.mpf(c), zeroprec=ZEROPREC_BITS) / norm


def laguerre_in_mpmath(x, c, n):
    """Return ``L_n(x - c)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return mpmath.laguerre(int(n), 0, mpmath.mpf(x) - mpmath.mpf(c), zeroprec=ZEROPREC_BITS)


def generalized_laguerre_in_mpmath(x, c, n, alpha, _reach):
    """Return ``L_n^(alpha)(x - c)``, divided by its value at 0, the binomial coefficient of ``n + alpha`` over
    ``n``."""
    with mpmath.workdps(MPMATH_DIGITS):
        value_at_argument = mpmath.laguerre(int(n), alpha, mpmath.mpf(x) - mpmath.mpf(c), zeroprec=ZEROPREC_BITS)
        return value_at_argument / mpmath.binomial(mpmath.mpf(n) + mpmath.mpf(alpha), int(n))


def bernoulli_in_mpmath(x, c, n, _a, _b):
    """Return ``B_n(x - c)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return mpmath.bernpoly(int(n), mpmath.mpf(x) - mpmath.mpf(c))


def euler_in_mpmath(x, c, n, _a, _b):
    """Return ``E_n(x - c)``, times ``pi^(n + 1)/(4*n!)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        factor = mpmath.pi ** (int(n) + 1) / (4 * mpmath.factorial(int(n)))
        return mpmath.eulerpoly(int(n), mpmath.mpf(x) - mpmath.mpf(c)) * factor


# ==================================================================================================
#  Products of factors
# ==================================================================================================
def wilkinson_in_mpmath(x, c, n):
    """Return the product over ``k = 1..n`` of ``(u - k)/k`` at ``u = x - c``, as mpmath's ``binomial(u - 1, n)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return mpmath.binomial(mpmath.mpf(x) - mpmath.mpf(c) - 1, int(n))


def second_wilkinson_in_mpmath(x, c, n):
    """Return the product over ``k = 1..n`` of ``(x - 2^-(k + c))``, through mpmath's q-Pochhammer symbol.

    The product equals ``x^n`` times the product over ``k = 0..n-1`` of ``(1 - z*q^k)``, with ``z = 2^-(1 + c)/x`` and
    ``q = 1/2``, and that second product is the q-Pochhammer symbol.
    """
    with mpmath.workdps(MPMATH_DIGITS):
        x_exact = mpmath.mpf(x)
        z = mpmath.mpf(2) ** (-(1 + mpmath.mpf(c))) / x_exact
        return x_exact ** int(n) * mpmath.qp(z, mpmath.mpf(1) / 2, int(n))


# ==================================================================================================
#  Specs
# ==================================================================================================
MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=mpmath_function,
        x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 0.03, 1 / 6, 0.37, 0.5, 0.77, 5 / 6, 1.0),
    )
    for formula_number, mpmath_function in (
        ((2, 1, 2, 1), chebyshev_first_kind_in_mpmath),
        ((2, 1, 2, 2), chebyshev_second_kind_in_mpmath),
        ((2, 1, 2, 3), legendre_in_mpmath),
        ((2, 1, 2, 4), gegenbauer_in_mpmath),
        ((2, 1, 2, 5), jacobi_in_mpmath),
        ((2, 1, 2, 6), hermite_in_mpmath),
        ((2, 1, 2, 7), laguerre_in_mpmath),
        ((2, 1, 2, 8), bernoulli_in_mpmath),
        ((2, 1, 2, 9), wilkinson_in_mpmath),
        ((2, 1, 2, 10), second_wilkinson_in_mpmath),
        ((2, 1, 2, 11), associated_legendre_in_mpmath),
        ((2, 1, 2, 12), generalized_laguerre_in_mpmath),
        ((2, 1, 2, 13), euler_in_mpmath),
    )
)
