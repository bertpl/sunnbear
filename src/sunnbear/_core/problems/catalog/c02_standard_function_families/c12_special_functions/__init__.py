"""This category holds the special functions of mathematical physics and analysis, 1 subcategory per kind of function.

The special functions are those that the NIST Digital Library of Mathematical Functions (DLMF,
https://dlmf.nist.gov) defines, such as the gamma function and the Bessel functions, and the sinc function with its
related kernels.

Every formula is ``F(x - c) - F(r)``, with ``F`` the special function at its usual scale:

- ``r`` is the location of the root at ``c = 0``, and ``F(r)`` the level of the root;
- the interval runs between features of ``F``, such as its zeros, extrema and poles, which the formula's parameters
  locate;
- ``c`` shifts x, so the root lies at ``x = r + c``.

Next to the root, ``f`` keeps its relative accuracy in 2 ways:

- where the value of ``F`` is a sum whose terms cancel, the module of ``F`` in
  `sunnbear._core.utils.math_functions.special_functions` computes ``F`` with double-double arithmetic;
- where ``F(r)`` is close to an extremum or a limit of ``F``, the formula subtracts the 2 values of ``F`` in a form
  that does not cancel; each formula's docstring gives that form.

The formulas have no scale parameter, because the benchmark's ``xtol`` is a fixed fraction of the interval's width:
scaling ``F`` along x, with its interval, gives the same test problem.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_sinc_function_and_related_kernels, c02_gamma_function_and_related_functions


class SpecialFunctions(FormulaCategory):
    """`SpecialFunctions` is the category of the special functions of mathematical physics and analysis."""

    number = (2, 12)
    name = "Special functions"
    description = (
        "Special functions of mathematical physics and analysis, as the NIST Digital Library of Mathematical "
        "Functions defines them, shifted down by their value at the root, with the root next to a zero, an extremum "
        "or a pole of the function, grouped by the kind of function."
    )
