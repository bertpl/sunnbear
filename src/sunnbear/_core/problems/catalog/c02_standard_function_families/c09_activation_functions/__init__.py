"""This category holds activation functions of neural networks: functions that are close to a line on 1 side.

Every formula is ``A(x - c - x0) - A(-x0)`` on ``[a, b]``, ``a < 0 < b``, with ``A`` the activation function, as
`GompertzFunction` is:

- the root lies at ``x = c``, so ``x - c`` is exact next to the root;
- ``x0`` is the location of the activation's origin, where its argument is 0, relative to the root: ``x0`` sets where on
  the curve the root lies, at the level ``A(-x0)``;
- ``a`` and ``b`` are the bounds of the interval.

Each formula computes the difference of the 2 values of ``A`` in a form that is exact in ``x - c``. Subtracting the 2
values would round the function to exactly 0 on an interval of x about 1 ulp of ``x0`` wide around the root.

A scale of ``x`` would add nothing to a formula, because the benchmark's ``xtol`` is a fixed fraction of the interval's
width: the activations' own scales, such as softplus's and swish's ``beta``, only scale x and f.

`helpers` holds the 3 recipes that every formula shares.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_gaussian_error_linear_unit,
    f02_swish,
    f03_softplus,
    f04_exponential_linear_unit,
    f05_mish,
    f06_softsign,
)


class ActivationFunctions(FormulaCategory):
    """`ActivationFunctions` is the category of activation functions of neural networks."""

    number = (2, 9)
    name = "Activation functions"
    description = (
        "Activation functions of neural networks, each close to a line on 1 side of its origin, with the root on that "
        "line, in the tail on the other side, or at the origin."
    )
