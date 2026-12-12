"""`ShiftAmount` is the amount of a shift per unit of ``c`` that `ShiftsXOrY` declares, or `UNDECLARED_SHIFT_AMOUNT`."""

from collections.abc import Callable
from enum import Enum


# ==================================================================================================
#  UndeclaredShiftAmount
# ==================================================================================================
class UndeclaredShiftAmount(Enum):
    """`UndeclaredShiftAmount` marks a shift along an axis whose amount per unit of ``c`` a formula does not declare."""

    UNDECLARED = "undeclared"


UNDECLARED_SHIFT_AMOUNT = UndeclaredShiftAmount.UNDECLARED

# ShiftAmount is the amount of a shift per unit of c, as a formula declares it: a number, a function of parameters of
# the formula, or UNDECLARED_SHIFT_AMOUNT
type ShiftAmount = float | Callable[..., float] | UndeclaredShiftAmount
