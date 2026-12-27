"""This category holds the 6 hyperbolic functions, and the inverses of ``sinh``, ``cosh`` and ``tanh``.

The hyperbolic functions give 4 behaviors absent from the polynomials and the power functions:

- growth as an exponential, for ``sinh`` and ``cosh``;
- a function that is close to a step, for ``tanh``;
- a pole on one side of the root and an exponential approach to a limit on the other, for ``coth`` and ``csch``;
- a crest whose flanks fall as an exponential toward 0, for ``sech``.

Each formula is the plain function, that function minus a level, or that function divided by its value at a bound.
Parameters set its interval.

A scale of ``x`` would add nothing: the benchmark's ``xtol`` is a fixed fraction of the interval's width, so
``sinh(s*x)`` on ``[-1, 1]`` and ``sinh(x)`` on ``[-s, s]`` are the same problem for every solver, up to rounding.

The category has 3 kinds of formulas, which differ in how ``c`` enters:

- **`HyperbolicSine`, `HyperbolicCosine`, `HyperbolicTangent` and `HyperbolicSecant` shift ``x`` by ``c``.** The
  function keeps its form, and ``c`` changes the values at the bounds, or where the step of ``tanh`` or the crest of
  ``sech`` lies.
- **`HyperbolicCotangent` and `HyperbolicCosecant` shift ``x`` by a negative ``c``, and stretch ``x`` about 0 for a
  positive one.** A shift by a positive ``c`` would move the function's pole at 0 toward the interval.
- **`InverseHyperbolicSine`, `InverseHyperbolicCosine` and `InverseHyperbolicTangent` add ``c`` to the function
  value.** A shift of ``x`` would move the edge of ``acosh``'s domain and the poles of ``atanh`` into the interval.

Each of the 3 inverse hyperbolic formulas divides the function by its value at a bound, so that every candidate of a
formula has the same c-range.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_hyperbolic_sine,
    f02_hyperbolic_cosine,
    f03_hyperbolic_tangent,
    f04_hyperbolic_cotangent,
    f05_hyperbolic_secant,
    f06_hyperbolic_cosecant,
    f07_inverse_hyperbolic_sine,
    f08_inverse_hyperbolic_cosine,
    f09_inverse_hyperbolic_tangent,
)


class HyperbolicFunctions(FormulaCategory):
    """`HyperbolicFunctions` is the category of the hyperbolic functions and their inverses."""

    number = (2, 6)
    name = "Hyperbolic functions"
    description = (
        r"The 6 hyperbolic functions, and the inverses of $\sinh$, $\cosh$ and $\tanh$. $\sinh$ and $\cosh$ grow "
        r"exponentially, and their inverses logarithmically. $\tanh$ is close to a step, $\coth$ and "
        r"$\operatorname{csch}$ fall from a pole and flatten, and $\operatorname{sech}$ is a crest with nearly flat "
        r"tails. $\operatorname{arcosh}$ starts at the edge of its domain, and $\operatorname{artanh}$ is steep next "
        r"to its poles."
    )
