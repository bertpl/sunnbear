"""The double exponential (3.2.1.1) agrees with mpmath, from its flat left tail up to overflow, and keeps its sign and
its precision next to its root."""

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

_DOUBLE_EXPONENTIAL_NUMBER = (3, 2, 1, 1)
# The benchmark's bisection evaluates f 40 times, which narrows the interval to about 2^-40 of its width; the sign test
# evaluates the formula at 1/16 of that narrowed width from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -0.25])
def test_double_exponential_has_the_sign_of_the_offset_next_to_its_root(c):
    """At ``2^-44`` of the interval's width on each side of the root, every candidate is negative left of the root and
    positive right of it, also where the root lies in the flat left tail and ``exp(exp(z))`` rounds to 1 on
    both sides of it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_DOUBLE_EXPONENTIAL_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r, d1, d2 = candidate.id.param_values
        root = r + (d1 + d2) * c
        distance = (d1 + d2) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        assert candidate.xc_fun(root - distance, c) < 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) > 0.0, candidate.id


@pytest.mark.parametrize("c", [0.0, 0.125])
@pytest.mark.parametrize(
    "param_values",
    [
        pytest.param((0.0, 1e-11, 1e-11), id="nearly-linear"),
        pytest.param((0.0, 1.0, 1.0), id="moderate-interval"),
        pytest.param((-4.0, 10.0, 1.0), id="start-of-the-growth"),
        pytest.param((0.0, 1e6, 1.0), id="long-flat-left-tail"),
        pytest.param((-100.0, 1000.0, 100.0), id="root-in-the-flat-tail"),
        pytest.param((-600.0, 1.0, 600.0), id="root-deep-in-the-flat-tail"),
        pytest.param((5.0, 10.0, 1.5), id="up-to-the-overflow"),
    ],
)
def test_double_exponential_agrees_with_mpmath(param_values, c):
    """The formula is within 1e-12 of mpmath, relatively, at x-values from the bounds to ``10^-9`` of the interval's
    width from the root."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_DOUBLE_EXPONENTIAL_NUMBER).build_candidate(param_values)
    r, d1, d2 = param_values
    width, shift = d1 + d2, (d1 + d2) * c
    root = r + shift
    a, b = candidate.a, candidate.b

    # --- act / assert -----------------
    for x in (a, 0.5 * (a + root), root - 1e-9 * width, root + 1e-9 * width, 0.5 * (root + b), b):
        # Next to the root at -600, the 2 double exponentials differ from 1 by less than 10^-250, so their difference
        # needs far more than 250 digits.
        with mpmath.workdps(600):
            y = mpmath.mpf(x) - mpmath.mpf(shift)
            expected = float(mpmath.exp(mpmath.exp(y)) - mpmath.exp(mpmath.exp(mpmath.mpf(r))))
        assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), x
