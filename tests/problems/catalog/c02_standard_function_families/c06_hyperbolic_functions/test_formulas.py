"""`HyperbolicTangent` keeps full precision next to the root, where subtracting 2 nearly equal values would cancel their
leading digits."""

import math

import mpmath

from sunnbear._core.problems.core import FormulaRegistry

# mpmath computes the reference values with this many decimal digits.
MPMATH_DIGITS = 50


def test_hyperbolic_tangent_keeps_full_precision_at_every_d():
    """From ``d = 10^-15`` to ``d = 1``, `HyperbolicTangent` agrees with ``1 + tanh(x) - d`` from mpmath at x-values
    around the root, to within a few ulps of the larger of ``1 + tanh(x)`` and ``d``.

    Computed by adding 1 to ``tanh(x)``, ``1 + tanh(x)`` has an error of about 1e-16 whatever its size, which next to
    a root at ``d = 10^-15`` is about 10 % of ``d``.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 6, 3))
    # the formula computes f with a different expression up to `MAX_D_FOR_EXP_EVALUATION` than above it, so the values
    # cover both
    d_values = (1e-15, 1e-13, 1e-11, 1e-9, 1e-7, 1e-5, 1e-3, 0.01, 0.1, 0.3, 0.5, 0.51, 0.7, 0.9, 1.0)

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for d in d_values:
            # at c = 0 the function does not depend on b, as long as the root lies inside the interval
            candidate = formula.build_candidate((100.0, d))
            root = math.atanh(d - 1.0)
            for x in (root - 1.0, root - 1e-6, root, root + 1e-6, root + 1.0):
                one_plus_tanh = 1 + mpmath.tanh(mpmath.mpf(x))
                expected = float(one_plus_tanh - d)
                max_error = 8 * math.ulp(max(float(one_plus_tanh), d))
                assert abs(candidate.xc_fun(x, 0.0) - expected) <= max_error, (candidate.id, x)
