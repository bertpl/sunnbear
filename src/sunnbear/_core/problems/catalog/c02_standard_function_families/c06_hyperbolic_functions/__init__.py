"""This category holds the hyperbolic functions ``sinh``, ``cosh``, ``tanh`` and ``coth``, and inverses of the first 3.

The hyperbolic functions give 3 behaviors absent from the polynomials and the power functions:

- growth as an exponential, for ``sinh`` and ``cosh``;
- a function that is close to a step, for ``tanh``;
- a pole on one side of the root and an exponential approach to a limit on the other, for ``coth``.

Each formula is the plain function, that function minus a level, or that function divided by its value at a bound.
Parameters set its interval.

A scale of ``x`` would add nothing: the benchmark's ``xtol`` is a fixed fraction of the interval's width, so
``sinh(s*x)`` on ``[-1, 1]`` and ``sinh(x)`` on ``[-s, s]`` are the same problem for every solver, up to rounding.

The category has 3 kinds of formulas, which differ in how ``c`` enters:

- **`HyperbolicSine`, `HyperbolicCosine` and `HyperbolicTangent` shift ``x`` by ``c``.** The function keeps its form,
  and ``c`` changes the values at the bounds or, for ``tanh``, where the step lies.
- **`HyperbolicCotangent` shifts ``x`` by a negative ``c``, and stretches ``x`` about 0 for a positive one.** A shift by
  a positive ``c`` would move the pole of ``coth`` at 0 toward the interval.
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
    f05_inverse_hyperbolic_sine,
    f06_inverse_hyperbolic_cosine,
    f07_inverse_hyperbolic_tangent,
)


class HyperbolicFunctions(FormulaCategory):
    """`HyperbolicFunctions` is the category of the hyperbolic functions and their inverses."""

    number = (2, 6)
    name = "Hyperbolic functions"
    description = (
        r"The hyperbolic functions $\sinh$, $\cosh$, $\tanh$ and $\coth$, and inverses of the first 3. Most of them "
        r"grow exponentially or logarithmically; $\tanh$ is close to a step, $\coth$ falls from a pole and flattens, "
        r"$\operatorname{arcosh}$ starts at the edge of its domain, and $\operatorname{artanh}$ is steep next to its "
        r"poles."
    )
