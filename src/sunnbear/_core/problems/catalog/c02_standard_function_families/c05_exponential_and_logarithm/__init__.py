"""This category holds the exponential function, the logarithm, and 2 named functions built from the exponential.

Each function is steep in one part of its interval and flat in another:

- **The exponential function** is nearly flat for large negative ``x`` and grows fast for large positive ``x``.
- **The logarithm** is steep next to its singularity at 0 and flat away from it.
- **The Lambert W equation** ``u*exp(u) = r*exp(r)``, in the unknown ``u`` for a constant ``r``, is flat next to the
  minimum of ``u*exp(u)`` and grows as an exponential beyond it.
- **The Gompertz function** is a double exponential, flat toward 0 on the left and toward 1 on the right.

A scale of ``x`` would add nothing to a formula: the benchmark's ``xtol`` is a fixed fraction of the interval's width,
so ``exp(s*x)`` on ``[-1, 1]`` and ``exp(x)`` on ``[-s, s]`` are the same problem for every solver, up to rounding.

Instead, each formula's parameters set its interval, and for some formulas also where on the curve the root lies.

The formulas differ in how ``c`` enters:

- **In most formulas, ``c`` shifts ``x``.** The function keeps its form, and ``c`` moves the root along the curve.
- **`Logarithm` adds ``c`` to the function value instead.** A shift of ``x`` would move the singularity into the
  interval.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_exponential, f02_logarithm, f03_lambert_w_equation, f04_gompertz_function


class ExponentialAndLogarithm(FormulaCategory):
    """`ExponentialAndLogarithm` is the category of the exponential, the logarithm and functions built from exp."""

    number = (2, 5)
    name = "Exponential and logarithm"
    description = (
        "The exponential function, the logarithm, the defining equation of the Lambert W function and the Gompertz "
        "function, each steep in one part of its interval and flat in another."
    )
