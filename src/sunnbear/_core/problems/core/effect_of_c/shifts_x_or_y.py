"""`ShiftsXOrY` is the way of applying ``c`` that shifts the function along the x-axis, the y-axis or both."""

import inspect
from collections.abc import Callable, Mapping
from dataclasses import dataclass

from .base import EffectOfC
from .curve_shifts_per_unit_of_c import CurveShiftsPerUnitOfC
from .shift_amount import ShiftAmount, UndeclaredShiftAmount


# ==================================================================================================
#  ShiftsXOrY
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ShiftsXOrY(EffectOfC):
    """`ShiftsXOrY` is the way of applying ``c`` that shifts the function along the x-axis, the y-axis or both.

    With ``s_x = x_shift_per_unit_of_c`` and ``s_y = y_shift_per_unit_of_c``, the formula's code computes
    ``f(x, c) = f(x - s_x*c, 0) + s_y*c``. A positive shift moves the curve right or up, so a formula whose code
    computes ``x - 10.0*c`` declares ``x_shift_per_unit_of_c=10.0``.

    Each of the 2 amounts is:

    - None (default), where ``c`` does not shift the function along that axis;
    - a number;
    - a function of parameters of the formula, whose arguments are named as the formula names its parameters, such as
      ``lambda n: 1 / (n * n)``;
    - `UNDECLARED_SHIFT_AMOUNT`, where ``c`` shifts the function along that axis by an amount that the formula does not
      declare; then `compute_curve_shifts_per_unit_of_c` returns None. A formula whose ``c`` also multiplies the
      function's values by a factor ``g(c)`` declares `UNDECLARED_SHIFT_AMOUNT`, because its curve does not follow the
      form above.

    Raises:
        ValueError: At construction, if neither amount is given.
    """

    x_shift_per_unit_of_c: ShiftAmount | None = None
    y_shift_per_unit_of_c: ShiftAmount | None = None

    def __post_init__(self) -> None:
        """Reject a declaration that shifts the function along neither axis."""
        if self.x_shift_per_unit_of_c is None and self.y_shift_per_unit_of_c is None:
            raise ValueError("ShiftsXOrY needs a shift along the x-axis, the y-axis or both.")

    @property
    def sentence(self) -> str:
        """Return the way of applying ``c`` as a sentence for a reader, naming the axes that ``c`` shifts along."""
        if self.y_shift_per_unit_of_c is None:
            return "Shifts the function along the x-axis."
        elif self.x_shift_per_unit_of_c is None:
            return "Shifts the function along the y-axis."
        else:
            return "Shifts the function along the x-axis and the y-axis."

    @property
    def has_declared_curve_shifts(self) -> bool:
        """Return whether neither amount is `UNDECLARED_SHIFT_AMOUNT`, so that the declaration gives the shifts."""
        amounts = (self.x_shift_per_unit_of_c, self.y_shift_per_unit_of_c)
        return not any(isinstance(amount, UndeclaredShiftAmount) for amount in amounts)

    def compute_curve_shifts_per_unit_of_c(self, params: Mapping[str, float]) -> CurveShiftsPerUnitOfC | None:
        """Return the declared shifts at the test problem's parameter values, or None if an amount is undeclared.

        An axis that ``c`` does not shift along has a shift of 0.
        """
        x_amount, y_amount = self.x_shift_per_unit_of_c, self.y_shift_per_unit_of_c
        if isinstance(x_amount, UndeclaredShiftAmount) or isinstance(y_amount, UndeclaredShiftAmount):
            return None
        else:
            return CurveShiftsPerUnitOfC(
                x_shift_per_unit_of_c=self._evaluate_amount(x_amount, params),
                y_shift_per_unit_of_c=self._evaluate_amount(y_amount, params),
            )

    def validate_against_param_names(self, param_names: tuple[str, ...]) -> None:
        """Check that each amount that is a function names only parameters of the formula.

        Raises:
            ValueError: If an amount's function names a parameter that is not in `param_names`, or takes ``*args`` or
                ``**kwargs``.
        """
        for amount in (self.x_shift_per_unit_of_c, self.y_shift_per_unit_of_c):
            if not (amount is None or isinstance(amount, int | float | UndeclaredShiftAmount)):
                unknown_names = [name for name in self._amount_param_names(amount) if name not in param_names]
                if unknown_names:
                    raise ValueError(
                        f"A shift's amount names the parameters {unknown_names}, which the formula does not declare; "
                        f"its parameters are {list(param_names)}."
                    )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _evaluate_amount(amount: float | Callable[..., float] | None, params: Mapping[str, float]) -> float:
        """Return a declared amount at the parameter values `params`."""
        if amount is None:
            return 0.0
        elif isinstance(amount, int | float):
            return float(amount)
        else:
            names = ShiftsXOrY._amount_param_names(amount)
            return float(amount(**{name: params[name] for name in names}))

    @staticmethod
    def _amount_param_names(amount: Callable[..., float]) -> tuple[str, ...]:
        """Return the names of the arguments of an amount's function.

        Raises:
            ValueError: If the function takes ``*args`` or ``**kwargs``, whose names say nothing of the parameters.
        """
        parameters = inspect.signature(amount).parameters.values()
        if any(p.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD) for p in parameters):
            raise ValueError("A shift's amount must name its parameters, not take *args or **kwargs.")
        else:
            return tuple(p.name for p in parameters)
