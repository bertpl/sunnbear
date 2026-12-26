"""This category holds activation functions of neural networks, most of them close to a line on 1 side.

Every formula except `LeakyReLU` is ``A(x - c - x0) - A(-x0)`` on ``[a, b]``, ``a < 0 < b``, with ``A`` the activation
function, the same form that `GompertzFunction` uses:

- the root lies at ``x = c``, so ``x - c`` is exact next to the root;
- ``x0`` is the location of the activation's origin, where the argument of ``A`` is 0, relative to the root: ``x0``
  sets where on the curve the root lies, and ``A(-x0)``, the level of the root, is the value of ``A`` at the root;
- ``a`` and ``b`` are the bounds of the interval.

Each of these formulas computes the difference of the 2 values of ``A`` in a form whose rounding error stays small
relative to ``x - c``, so it keeps full precision next to the root.

Subtracting the 2 values would round the function to exactly 0 on an interval around the root as wide as about the
spacing of the floats near ``x0``.

A parameter that scales ``x`` would add nothing to a formula, because the benchmark's ``xtol`` is a fixed fraction of
the interval's width: the activations' own scales, such as softplus's and swish's ``beta``, only scale x and f.

`LeakyReLU` has no ``x0``, ``a`` or ``b``: it is 2 straight lines that always meet at the root, on the fixed interval
``[-1, 1]``.

Softsign is the only activation of the category with algebraic tails. Leaky ReLU has no tail, because it is a straight
line on each side of its root. The others have exponential or Gaussian tails.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_gaussian_error_linear_unit,
    f02_swish,
    f03_softplus,
    f04_exponential_linear_unit,
    f05_mish,
    f06_softsign,
    f07_leaky_relu,
)


class ActivationFunctions(FormulaCategory):
    """`ActivationFunctions` is the category of activation functions of neural networks."""

    number = (2, 11)
    name = "Activation functions"
    description = (
        "Activation functions of neural networks, most of them close to a line on 1 side of their origin, with the "
        "root on either side of the origin or at it."
    )
