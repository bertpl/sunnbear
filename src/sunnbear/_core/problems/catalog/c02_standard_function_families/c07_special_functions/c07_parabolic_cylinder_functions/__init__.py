"""This category holds the parabolic cylinder functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_parabolic_cylinder_function_d, f02_parabolic_cylinder_function_v


class ParabolicCylinderFunctions(FormulaCategory):
    """`ParabolicCylinderFunctions` is the category of the parabolic cylinder functions."""

    number = (2, 7, 7)
    name = "Parabolic cylinder functions"
    description = (
        r"The parabolic cylinder functions $D_\nu$ and $V$, which solve the same differential equation. On the right, "
        r"$D_\nu$ falls to a flat tail, and $V$ grows faster than an exponential. On the left, both in general go to "
        r"plus or minus infinity just as fast. In between, they can have many waves."
    )
