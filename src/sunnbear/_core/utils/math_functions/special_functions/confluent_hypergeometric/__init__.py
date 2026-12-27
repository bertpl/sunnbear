"""This package holds the confluent hypergeometric functions of Kummer, Tricomi and Whittaker.

The functions with the prefix ``dd_`` compute in double-double arithmetic and return a double-double, so that the
difference of 2 of their values, or of a value and a level, keeps its accuracy where the 2 nearly cancel.

- `kummer_m`: Kummer's function ``M(a, b, x)``, also called 1F1;
- `tricomi_u`: Tricomi's function ``U(a, b, x)``;
- `whittaker`: the Whittaker functions of the 1st and 2nd kind, ``M_(kappa,mu)(x)`` and ``W_(kappa,mu)(x)``.

These modules serve the 3 modules above:

- `helpers`: the test whether a parameter is 0, -1, -2, ...;
- `series`: the power series of ``M``, and the divergent series in the expansions for a large argument;
- `tricomi_u_connection_formula`: ``U`` for a small ``x``, as a combination of 2 power series;
- `tricomi_u_miller_recurrence`: ``U`` for a moderate ``x``, by Miller's backward recurrence.
"""

from .kummer_m import dd_kummer_m
from .tricomi_u import dd_tricomi_u
from .whittaker import dd_whittaker_m, dd_whittaker_w

__all__ = ["dd_kummer_m", "dd_tricomi_u", "dd_whittaker_m", "dd_whittaker_w"]
