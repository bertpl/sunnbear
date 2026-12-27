import mpmath

from sunnbear._core.utils.math_functions.special_functions.hardy_z.logarithms_of_integers import dd_log_of_integer


def test_dd_log_of_integer_agrees_with_mpmath():
    """The absolute error of ``ln(n)`` is at most 1e-30, for every ``n`` in the table and for some above it."""
    # --- act / assert -----------------
    with mpmath.workdps(50):
        for n in (*range(1, 1025), 1025, 1031, 5000, 10**6):
            logarithm = dd_log_of_integer(n)
            assert abs(mpmath.mpf(logarithm.hi) + mpmath.mpf(logarithm.lo) - mpmath.log(n)) <= 1e-30, n
