"""`compute_curve_shifts_per_unit_of_c` returns how far a test problem's curve moves per unit of c."""

from sunnbear._core.problems.core import CandidateTestProblem, CurveShiftsPerUnitOfC, TestProblem


def compute_curve_shifts_per_unit_of_c(problem: CandidateTestProblem | TestProblem) -> CurveShiftsPerUnitOfC | None:
    """Return how far `problem`'s curve moves per unit of ``c``, or None where its formula declares no shifts.

    The curve at ``c`` is the curve at ``c = 0``, moved by ``c`` times the shifts:
    ``f(x, c) = f(x - x_shift_per_unit_of_c*c, 0) + y_shift_per_unit_of_c*c``, where a positive shift moves the curve
    right or up. So 1 description of the curve at ``c = 0`` is enough to draw the curve at every value of ``c`` that
    `compute_c_values_of_mc_tuples` returns, if it spans from the smallest ``a - x_shift_per_unit_of_c*c`` to the
    largest ``b - x_shift_per_unit_of_c*c`` over those values of ``c``, which `describe_function_curve`'s `x_start` and
    `x_end` set. The test problem's interval ``[a, b]`` alone, the default, leaves out a stretch next to 1 bound.

    The result follows from the formula's `effect_of_c` and the parameter values alone, without an evaluation of f.
    """
    effect_of_c = problem.formula.effect_of_c
    if effect_of_c is None:
        return None
    else:
        param_values_by_name = dict(zip(problem.id.param_names, problem.id.param_values, strict=True))
        return effect_of_c.compute_curve_shifts_per_unit_of_c(param_values_by_name)
