"""`CurveShiftsPerUnitOfC` holds how far a test problem's curve moves per unit of ``c`` along each axis."""

from dataclasses import dataclass


# ==================================================================================================
#  CurveShiftsPerUnitOfC
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class CurveShiftsPerUnitOfC:
    """`CurveShiftsPerUnitOfC` holds how far a test problem's curve moves per unit of ``c`` along each axis.

    The curve at ``c`` is the curve at ``c = 0``, moved by ``c`` times these shifts:
    ``f(x, c) = f(x - x_shift_per_unit_of_c*c, 0) + y_shift_per_unit_of_c*c``. A positive shift moves the curve right
    or up.

    Over the test problem's interval ``[a, b]``, the curve at ``c`` therefore comes from the curve at ``c = 0`` over
    ``[a - x_shift_per_unit_of_c*c, b - x_shift_per_unit_of_c*c]``, which reaches outside the interval at 1 end.
    """

    x_shift_per_unit_of_c: float
    y_shift_per_unit_of_c: float
