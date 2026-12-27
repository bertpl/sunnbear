"""This category holds polynomials that a reference work lists by name, such as the Legendre polynomials.

A test problem needs a sign change over its interval, so the interval has to hold an odd number of the polynomial's
real zeros. Most polynomials of the category have as many real zeros as their degree ``n``, and their interval
depends on whether ``n`` is odd or even:

- an odd ``n`` takes an interval that holds every zero;
- an even ``n`` takes an interval that leaves out 1 zero, the lowest.

In the other formulas, the interval does not depend on whether the degree is odd or even:

- `BernoulliPolynomial` and `EulerPolynomial` take both bounds as parameters, because most of their zeros are complex at
  a high degree.
- `AssociatedLegendrePolynomial` takes the distances from the interval's bounds to the ends of the function's domain, -1
  and 1, as parameters. The function is 0 at those ends too, so both bounds have to lie inside the domain. Its ``n`` is
  the number of zeros between the 2 ends, not the degree.
- `GeneralizedLaguerrePolynomial` takes odd degrees only. Its interval holds every zero, and a parameter sets how far it
  reaches beyond them.

In every formula but `ChebyshevFirstKindPolynomial`, ``c`` moves the zeros along the x-axis:

- by a shift of ``x`` in most of them;
- by a common factor in `SecondWilkinsonPolynomial`;
- by a stretch of ``x`` about an end of the domain in `AssociatedLegendrePolynomial`.

Moving the zeros changes neither the function's form nor, across the calibrated range of ``c``, the number of its sign
changes in the interval.

The function's values at the bounds of the interval do change with ``c``, and those values decide a solver's first
steps.

The formulas of the polynomials that are orthogonal on ``[-1, 1]`` come first in the category.
`AssociatedLegendrePolynomial`, which is not a polynomial for an odd order, does not count as one of them.

`helpers` holds the rule for the intervals of the polynomials that are orthogonal on ``[-1, 1]``, and the function
`chebyshev_legendre_recipe`, which returns the recipe of the Chebyshev and Legendre polynomials.

Each formula of a polynomial orthogonal on ``[-1, 1]``, except `ChebyshevFirstKindPolynomial`, shifts ``x`` by
``c/n^2``, because its zeros next to the bounds lie about ``1/n^2`` apart.

The formulas whose values grow quickly as the degree rises end the sweep of their degree at a limit on their range of
values: at ``c = 0``, the largest absolute value on the interval is at most ``10^VALUE_RANGE_EXPONENT_LIMIT`` times
the lowest peak of the absolute value between 2 neighboring roots. `VALUE_RANGE_EXPONENT_LIMIT` lives in `helpers`.

`SecondWilkinsonPolynomial`, `GeneralizedLaguerrePolynomial` and `EulerPolynomial` are the exceptions to this limit:
their recipes go beyond it.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_chebyshev_polynomial_1st_kind,
    f02_chebyshev_polynomial_2nd_kind,
    f03_legendre_polynomial,
    f04_gegenbauer_polynomial,
    f05_jacobi_polynomial,
    f06_hermite_polynomial,
    f07_laguerre_polynomial,
    f08_bernoulli_polynomial,
    f09_wilkinson_polynomial,
    f10_second_wilkinson_polynomial,
    f11_associated_legendre_polynomial,
    f12_generalized_laguerre_polynomial,
    f13_euler_polynomial,
)


class NamedPolynomials(FormulaCategory):
    """`NamedPolynomials` is the category of polynomials that a reference work lists by name."""

    number = (2, 1, 2)
    name = "Named polynomials"
    description = (
        "Polynomials with a standard name, such as the Legendre and the Chebyshev polynomials. For most polynomials, "
        "the interval holds every root for an odd degree, and every root but the lowest for an even degree. For the "
        "associated Legendre, the Bernoulli and the Euler polynomials, parameters give the interval."
    )
