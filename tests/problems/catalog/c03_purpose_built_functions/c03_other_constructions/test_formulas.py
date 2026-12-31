"""These tests cover these properties of the recursive and self-similar patterns (category 3.3.1):

- the recursive wobbles have the roots of their recursion, and cross 0 at each root as a simple root (recursive wobble
  1) or like the distance to the root to the power ``p`` (recursive wobble 2);
- recursive wobble 2 is the signed power of recursive wobble 1;
- the log-periodic swings are the same curve at every scale, and change sign only at their root.
"""

import itertools
import math

import numpy as np
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.math_functions import signed_power
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

_RECURSIVE_WOBBLE_1_NUMBER = (3, 3, 1, 1)
_RECURSIVE_WOBBLE_2_NUMBER = (3, 3, 1, 2)
_LOG_PERIODIC_SWINGS_NUMBER = (3, 3, 1, 3)

# Each entry holds a recursive wobble's formula number, and its parameter values after ``n`` and ``q``.
_RECURSIVE_WOBBLE_CASES = [
    pytest.param(_RECURSIVE_WOBBLE_1_NUMBER, (), id="recursive_wobble_1"),
    pytest.param(_RECURSIVE_WOBBLE_2_NUMBER, (0.25,), id="recursive_wobble_2_steep"),
    pytest.param(_RECURSIVE_WOBBLE_2_NUMBER, (4.0,), id="recursive_wobble_2_flat"),
]


def _roots_from_the_recursion(n: int, q: float) -> list[float]:
    """Return the sorted roots of a recursive wobble with ``n`` steps.

    ``g_i`` is the function after ``i`` steps. From the last step back to the first, the loop solves ``g_i(x) = y`` for
    ``g_(i-1)(x)``, starting from ``y = 0``. With ``t = s*g_(i-1)(x)`` and ``s = q^(i-1)``, that equation is
    ``t*(t^2 - 1)/(1 + t^2) = s*y``, which is the cubic ``t^3 - s*y*t^2 - t - s*y = 0``.
    """
    values = [0.0]
    for i in range(n, 0, -1):
        scale = q ** (i - 1)
        values = [
            float(t.real) / scale
            for y in values
            for t in np.roots([1.0, -scale * y, -1.0, -scale * y])
            if abs(t.imag) < 1e-9
        ]
    return sorted(values)


@pytest.mark.parametrize("formula_number, params_after_q", _RECURSIVE_WOBBLE_CASES)
@pytest.mark.parametrize(
    "n, q, n_roots", [(1, 2.0, 3), (4, 2.0, 9), (5, 3.3, 11), (2, 4.5, 9), (4, 4.5, 81), (3, 10.0, 27)]
)
def test_recursive_wobble_changes_sign_exactly_at_the_roots_of_the_recursion(
    formula_number, params_after_q, n, q, n_roots
):
    """A recursive wobble has ``2*n + 1`` roots for ``q`` below 3.33 and ``3^n`` above 4.24, all inside the interval,
    and its sign alternates from each gap between 2 roots to the next."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate((float(n), q, *params_after_q))
    roots = _roots_from_the_recursion(n, q)
    edges = [candidate.a, *roots, candidate.b]

    # --- act --------------------------
    signs = [
        math.copysign(1.0, candidate.xc_fun(left + share * (right - left), 0.0))
        for left, right in itertools.pairwise(edges)
        for share in (0.001, 0.5, 0.999)
    ]

    # --- assert -----------------------
    assert len(roots) == n_roots
    assert candidate.a < roots[0]
    assert roots[-1] < candidate.b
    assert signs == [sign for i in range(n_roots + 1) for sign in 3 * [-1.0 if i % 2 == 0 else 1.0]]


@pytest.mark.parametrize("formula_number, params_after_q", _RECURSIVE_WOBBLE_CASES)
@pytest.mark.parametrize("n, q", [(2, 2.0), (8, 2.0), (6, 3.3)])
def test_recursive_wobble_adds_no_root_near_its_center_for_a_small_q(formula_number, params_after_q, n, q):
    """For ``q`` below 3.33, the roots next to the center stay at -1 and 1 at every number of steps, so the function
    keeps 1 sign between the center and each of them."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate((float(n), q, *params_after_q))
    distances = [*np.geomspace(1e-6, 1e-2, 50), *np.linspace(0.01, 0.999, 200)]

    # --- act --------------------------
    signs_right = {math.copysign(1.0, candidate.xc_fun(float(distance), 0.0)) for distance in distances}
    signs_left = {math.copysign(1.0, candidate.xc_fun(-float(distance), 0.0)) for distance in distances}

    # --- assert -----------------------
    assert len(signs_right) == 1
    assert len(signs_left) == 1
    assert signs_right != signs_left


@pytest.mark.parametrize("formula_number, params_after_q", _RECURSIVE_WOBBLE_CASES)
def test_recursive_wobble_crosses_0_with_its_power_at_every_root(formula_number, params_after_q):
    """Next to each root, recursive wobble 1 grows in proportion to the distance from the root, and recursive wobble 2
    as that distance to the power ``p``."""
    # --- arrange ----------------------
    n, q = 3, 5.0
    power = params_after_q[0] if params_after_q else 1.0
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate((float(n), q, *params_after_q))

    # --- act / assert -----------------
    for root in _roots_from_the_recursion(n, q):
        for side in (-1.0, 1.0):
            f_near, f_far = candidate.xc_fun(root + side * 1e-7, 0.0), candidate.xc_fun(root + side * 8e-7, 0.0)
            assert f_far / f_near == pytest.approx(8.0**power, rel=1e-3), root


@pytest.mark.parametrize("n, q", [(1, 2.0), (8, 2.5), (3, 10.0)])
@pytest.mark.parametrize("p", [0.125, 0.5, 2.0, 16.0])
def test_recursive_wobble_2_is_the_signed_power_of_recursive_wobble_1(n, q, p):
    """At the same ``n``, ``q``, x and ``c``, recursive wobble 2 is the signed power of recursive wobble 1."""
    # --- arrange ----------------------
    wobble_1 = FormulaRegistry.formula_from_number(_RECURSIVE_WOBBLE_1_NUMBER).build_candidate((float(n), q))
    wobble_2 = FormulaRegistry.formula_from_number(_RECURSIVE_WOBBLE_2_NUMBER).build_candidate((float(n), q, p))

    # --- act / assert -----------------
    for c in (0.0, 0.3):
        for x in np.linspace(-3.0, 3.0, 41).tolist():
            assert wobble_2.xc_fun(x, c) == pytest.approx(signed_power(wobble_1.xc_fun(x, c), p), rel=1e-12), (x, c)


@pytest.mark.parametrize("log_amplitude, beta", [(1.0, 1.0), (5.0, 3.0), (100.0, 10.0)])
def test_log_periodic_swings_are_the_same_curve_at_every_scale(log_amplitude, beta):
    """Dividing the distance to the root by ``exp(2*pi/beta)`` divides the function by the same factor."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_LOG_PERIODIC_SWINGS_NUMBER).build_candidate((log_amplitude, beta))
    zoom_factor = math.exp(2.0 * math.pi / beta)

    # --- act / assert -----------------
    for x in (-0.9, -0.3, 0.05, 0.7):
        value, value_one_swing_closer = candidate.xc_fun(x, 0.0), candidate.xc_fun(x / zoom_factor, 0.0)
        assert value_one_swing_closer * zoom_factor == pytest.approx(value, rel=1e-10), x


@pytest.mark.parametrize("c", [0.0, 1e-3])
def test_log_periodic_swings_change_sign_only_at_their_root(c):
    """At every fixed test problem, the function is 0 at ``x = c``, and has the sign of ``x - c`` at distances from the
    root that span many decades."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_LOG_PERIODIC_SWINGS_NUMBER)
    distances = np.geomspace(1e-14, 0.9, 60)

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        assert candidate.xc_fun(c, c) == 0.0, candidate.id
        assert all(candidate.xc_fun(c + float(distance), c) > 0.0 for distance in distances), candidate.id
        assert all(candidate.xc_fun(c - float(distance), c) < 0.0 for distance in distances), candidate.id
