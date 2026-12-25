"""This category holds the power function ``x^p`` with a power that need not be a positive integer.

Such a power gives what no polynomial has:

- an infinite slope at a root, as for the square root;
- a root of fractional multiplicity;
- the edge of the function's domain;
- a pole.

The category's formulas come in these kinds:

- **On ``[-1, 1]``, a signed power:** `SignedPower1` and `SignedPower2` extend ``x^p`` to a negative x as
  ``sign(x)*abs(x)^p``, and differ in how ``c`` enters. `SignedReciprocalPower` extends the reciprocal power
  ``x^(-p)`` the same way, so that it changes sign at its pole.
- **On ``[d, 1]``, a power of a positive x,** where ``d`` is the distance from 0 to the lower bound of the interval:
  - `NearEdgePower` is ``x^p``, whose domain ends at 0;
  - `NearPolePower` is the reciprocal power, whose pole lies at 0, with its root closer to the lower bound for a larger
    ``p``;
  - `FarRootReciprocalPower` is the reciprocal power with its root at the interval's geometric middle, far from the
    pole.

  `NearEdgePower` and `NearPolePower` accept only the pairs of ``p`` and ``d`` that put a root inside the interval.
- **On ``[-1, 1]``, a power whose domain ends beyond the upper bound:** `FarEdgePower` is the power ``t^p`` of
  ``t = 1 - u/d``, with ``u = x - c``, scaled to slope 1 at its root ``u = 0``. The edge of its domain lies a
  distance ``d`` right of the root.

Every formula sweeps its power ``p`` on a logarithmic scale in at least 1 of its recipes. `helpers` holds the
shared axes of the recipes.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_signed_power_1,
    f02_signed_power_2,
    f03_near_edge_power,
    f04_near_pole_power,
    f05_signed_reciprocal_power,
    f06_far_root_reciprocal_power,
    f07_far_edge_power,
)


class PowerFunctions(FormulaCategory):
    """`PowerFunctions` is the category of power functions with a power that need not be a positive integer."""

    number = (2, 3)
    name = "Power functions"
    description = (
        r"The power $\x^p$ with an exponent $p$ that need not be a positive integer, so that the function can have an "
        "infinite slope at a root, a root of fractional multiplicity, the edge of its domain, or a pole."
    )
