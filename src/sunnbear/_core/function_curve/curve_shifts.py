"""`compute_curve_shifts_per_unit_of_c` returns how far a test problem's curve moves per unit of c."""

from sunnbear._core.problems.core import CurveShiftsPerUnitOfC, TestProblem


def compute_curve_shifts_per_unit_of_c(problem: TestProblem) -> CurveShiftsPerUnitOfC | None:
    """Return how far `problem`'s curve moves per unit of ``c``, or None where its formula declares no shifts.

    With the result's shifts ``s_x`` and ``s_y``, the curve at any ``c`` is the curve at ``c = 0`` moved by ``c`` times
    the shifts, ``f(x, c) = f(x - s_x*c, 0) + s_y*c``, so a caller can draw the curve at every value of ``c`` from
    `compute_c_values_of_mc_tuples` with 1 description of the curve at ``c = 0``.

    The result follows from the formula's `effect_of_c` and the parameter values alone, without an evaluation of f.
    """
    effect_of_c = problem.formula.effect_of_c
    if effect_of_c is None:
        return None
    else:
        param_values_by_name = dict(zip(problem.id.param_names, problem.id.param_values, strict=True))
        return effect_of_c.compute_curve_shifts_per_unit_of_c(param_values_by_name)
