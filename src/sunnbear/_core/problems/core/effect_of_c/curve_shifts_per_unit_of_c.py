"""`CurveShiftsPerUnitOfC` holds how far a test problem's curve moves per unit of ``c`` along each axis."""

from dataclasses import dataclass


# ==================================================================================================
#  CurveShiftsPerUnitOfC
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class CurveShiftsPerUnitOfC:
    """`CurveShiftsPerUnitOfC` holds how far a test problem's curve moves per unit of ``c`` along each axis.

    The curve at ``c`` is the curve at ``c = 0``, moved by ``c`` times these shifts, over the test problem's interval:
    ``f(x, c) = f(x - x_shift_per_unit_of_c*c, 0) + y_shift_per_unit_of_c*c``. A positive shift moves the curve right
    or up.
    """

    x_shift_per_unit_of_c: float
    y_shift_per_unit_of_c: float
