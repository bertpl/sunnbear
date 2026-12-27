"""This category holds the special functions of mathematical physics and analysis, 1 subcategory per kind of function.

The special functions are those that the NIST Digital Library of Mathematical Functions (DLMF,
https://dlmf.nist.gov) defines, such as the gamma function and the Bessel functions, and some that it does not list:

- the sinc function, the Dirichlet kernel and the Lanczos kernel;
- Hadamard's gamma function, which belongs with the gamma function;
- the Dirichlet eta function, which belongs with the zeta function.

Each subcategory corresponds to 1 chapter of the DLMF, and the subcategories are in the order of those chapters. The
exception is the subcategory of the sinc function and its related kernels: it comes first, because the DLMF has no
chapter on them.

The most common form is ``F(x - c) - F(r)``, with ``F`` the special function at its usual scale:

- ``r`` is the location of the root at ``c = 0``, and ``F(r)`` the level of the root;
- the interval holds, ends at or lies next to a zero, an extremum, a steep step or a flat point of ``F``, lies next to a
  singularity such as a pole, or lies where ``F`` approaches a limit or grows exponentially; the formula's parameters
  place the interval there;
- ``c`` shifts x, so the root lies at ``x = r + c``; if ``F`` is periodic, the interval can hold further roots, where
  ``F`` has the value ``F(r)`` again;
- the formula computes ``offset = x - c - r``, the offset of x from the root, with `offset_from_root`, which keeps
  ``offset`` nonzero on every float of x next to the root, and computes ``F(r + offset) - F(r)``; where the root is a
  zero of ``F`` that a table holds as a float64, ``F(r)`` is 0, and the formula computes ``F(r + offset)`` alone, as the
  formula's docstring says.

Next to the root, ``F(r + offset) - F(r)`` keeps its relative accuracy in 2 ways:

- where the value of ``F`` is a sum whose terms cancel, the module of ``F`` in
  `sunnbear._core.utils.math_functions.special_functions` computes ``F`` with double-double arithmetic;
- where ``F(r)`` is close to an extremum or a limit of ``F``, and for the elliptic integrals, ``li``, the modified
  Bessel functions, the 3rd Jacobi theta function, the Jacobi elliptic function dn and the Weierstrass elliptic
  function, the formula subtracts the 2 values of ``F`` in a form that does not cancel; each formula's docstring gives
  that form, or names the function that computes the difference.

The formula of the exponential integral ``Ei`` scales x by ``exp(-c)`` instead, about the singularity of ``Ei`` at 0.
``Ei`` goes to minus infinity on both sides of 0, so a shift of x could move the singularity into the interval while the
function keeps its signs at both bounds. 1 of its recipes subtracts no level, so that the root is the zero of ``Ei``.

The formula of the Bessel function of the 2nd kind scales x too, by ``exp(-c/n)`` with ``n`` the number of crests in the
interval, so that its pole at 0 never moves into the interval. It subtracts no level, so that its roots at ``c = 0`` are
the zeros of ``Y_nu``, and its interval can hold many of them.

The formula of the cosine integral ``Ci`` scales x in the same way, about the singularity of ``Ci`` at 0. It subtracts
no level either, and its interval can hold many of the zeros of ``Ci``.

The formulas of Tricomi's function ``U`` and the Whittaker functions scale x by ``exp(-c)``, about the singularity or
the start of the domain at 0. Those of the Whittaker functions subtract no level. The intervals of all 3 can hold many
roots.

These formulas shift x, and their level is not set by a root ``r``:

- the formulas of the digamma function, the Barnes G function, the parabolic cylinder function V, the 1st Jacobi theta
  function, the Jacobi elliptic functions sn and cn, the Weierstrass zeta and sigma functions and the Clausen function
  subtract no level, so that the roots of each formula at ``c = 0`` are the zeros of its function, and its interval can
  hold many of them;
- the formulas of the reciprocal gamma function, the Dirichlet kernel, the Fejér kernel, the parabolic cylinder function
  D, Kummer's function ``M`` and the Hardy Z function subtract a level that is a parameter of the formula, and their
  intervals can hold many roots;
- the formula of the sine integral ``Si`` subtracts a level that is set by its distance above ``pi/2``, the limit of
  ``Si``, because the interval can hold many roots.

The formulas of the Airy functions, their derivatives and the Scorer function Gi shift x too. Some of their recipes
subtract no level, and the others subtract ``F(r)`` at the rightmost root ``r``. The interval can hold many roots,
except in the recipes of Bi with a level, where it holds 1 root.

Other formulas shift x, or stretch it about a point that stays in place:

- the formulas of Stirling's approximation, the exponential integral ``E_n`` and the modified Bessel functions stretch x
  about the end of the domain at 0, so that this end never moves into the interval;
- the formula of the log-gamma function stretches x about a pole next to the root, so that no pole moves toward the
  root;
- the formula of the polygamma function stretches x about a pole next to the interval, so that no pole enters the
  interval;
- the formulas of Hadamard's gamma function and of the Scorer function Hi stretch x about the upper bound of the
  interval, so that the function does not overflow there;
- the formula of the logarithmic integral ``li`` stretches x about the singularity of ``li`` at 1, so that the
  singularity never moves into the interval;
- the formulas of the Riemann and Hurwitz zeta functions stretch x about the pole at 1, so that the pole never moves
  into the interval. Where the interval holds zeros of the Riemann zeta function, the formula of that function only
  shifts x, and subtracts no level;
- the formulas of the complete elliptic integrals and the polylogarithm stretch x about the end of the domain at 1, so
  that this end never moves into the interval;
- the formula of the Weierstrass elliptic function stretches x about its pole at 0 where the interval holds no pole, so
  that this pole never moves into the interval.

The formula of the polylogarithm subtracts no level, because its root is the zero of the polylogarithm at 0.

The formulas have no scale parameter, because the benchmark's ``xtol`` is a fixed fraction of the interval's width:
scaling ``F`` along x, with its interval, gives the same test problem.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_sinc_function_and_related_kernels,
    c02_gamma_function_and_related_functions,
    c03_exponential_logarithmic_sine_and_cosine_integrals,
    c04_error_function_and_related_functions,
    c05_airy_functions,
    c06_bessel_functions,
    c07_parabolic_cylinder_functions,
    c08_confluent_hypergeometric_functions,
    c09_elliptic_integrals,
    c10_theta_functions,
    c11_jacobi_elliptic_functions,
    c12_weierstrass_elliptic_functions,
    c13_zeta_and_related_functions,
)


class SpecialFunctions(FormulaCategory):
    """`SpecialFunctions` is the category of the special functions of mathematical physics and analysis."""

    number = (2, 7)
    name = "Special functions"
    description = (
        "Special functions of mathematical physics and analysis, nearly all as the NIST Digital Library of "
        "Mathematical Functions defines them, most of them minus their value at the root, on an interval that holds, "
        "ends at or lies next to a zero, an extremum, a steep step or a flat point of the function, lies next to a "
        "singularity such as a pole, or lies where the function approaches a limit or grows exponentially, grouped by "
        "the kind of function."
    )
