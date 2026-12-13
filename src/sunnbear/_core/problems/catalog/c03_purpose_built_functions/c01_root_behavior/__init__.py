"""This category holds formulas built around how a function behaves at its roots.

Its leaves:

- `AsymmetricRoot` (3.1.1) holds functions with 1 root whose 2 sides differ, in slope or in power;
- `ManyAsymmetricRoots` (3.1.2) holds the same on a sine, with several roots in the interval;
- `AsymmetricDiscontinuousRoot` (3.1.3) holds a line that jumps at its root.

The split power, which the formulas of the first 2 leaves share, is in `helpers`.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_asymmetric_root, c02_many_asymmetric_roots, c03_asymmetric_discontinuous_root


class RootBehavior(FormulaCategory):
    """`RootBehavior` is the category of formulas built around how a function behaves at its roots."""

    number = (3, 1)
    name = "Root behavior"
    description = (
        "Functions built around how they behave at their roots: a root whose 2 sides differ in slope or in power, "
        "alone or repeated on a sine, and a line that jumps at its root."
    )
