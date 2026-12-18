"""These tests cover these properties of the formulas of function behavior (category 3.2):

- the formulas of a high dynamic range (3.2.1) agree with mpmath across the ranges of their recipes, and keep their
  sign and their precision next to their root;
- the absolute value of the log-uniform noise steps (3.2.2.1) is constant on each step, the x-values with the same
  ``floor(n*x)``, and log-uniform over the steps;
- the line with noise (3.2.2.2) changes sign only at its root without additive noise, and its additive noise fills the
  range from ``-w2/2`` to ``w2/2`` around the line;
- the line with curved ends (3.2.3.1) deviates from the line ``x - c`` by ``w`` at the upper bound and by ``alpha*w`` at
  the lower bound;
- the line with ripples (3.2.4.1) agrees with mpmath across the ranges of its recipes, and changes sign only at its
  root;
- the tanh - topologist's sine (3.2.5.1) agrees with mpmath around its highest root, and is flat at 1 or -1 away from
  its roots at a large ``s``;
- the generalized topologist's sine (3.2.6.1) agrees with mpmath around its highest root.
"""

import math

import mpmath
import numpy as np
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.mpmath_comparison import assert_agrees_with_mpmath

_DOUBLE_EXPONENTIAL_NUMBER = (3, 2, 1, 1)
_SIGNED_POWER_EXPONENTIAL_NUMBER = (3, 2, 1, 2)
_SELF_POWER_FUNCTION_NUMBER = (3, 2, 1, 3)
_LOG_UNIFORM_NOISE_STEPS_NUMBER = (3, 2, 2, 1)
_LINE_WITH_NOISE_NUMBER = (3, 2, 2, 2)
_LINE_WITH_CURVED_ENDS_NUMBER = (3, 2, 3, 1)
_LINE_WITH_RIPPLES_NUMBER = (3, 2, 4, 1)
_TANH_TOPOLOGISTS_SINE_NUMBER = (3, 2, 5, 1)
_GENERALIZED_TOPOLOGISTS_SINE_NUMBER = (3, 2, 6, 1)
_HIGH_DYNAMIC_RANGE_FORMULAS = [formula for formula in FormulaRegistry.formulas() if formula.number[:3] == (3, 2, 1)]
# The benchmark's bisection evaluates f 40 times, which narrows the interval to about 2^-40 of its width; the sign test
# evaluates the formula at 1/16 of that narrowed width from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize("c", [0.0, 2.0**-30, 0.25, -0.25])
@pytest.mark.parametrize("formula", _HIGH_DYNAMIC_RANGE_FORMULAS, ids=lambda formula: formula.label)
def test_high_dynamic_range_formula_has_the_sign_of_the_offset_next_to_its_root(formula, c):
    """At ``2^-44`` of the interval's width on each side of the root, every candidate is negative left of the root and
    positive right of it, also where f is flat around the root."""
    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        params = dict(zip(formula.param_names, candidate.id.param_values, strict=True))
        width = params["d1"] + params["d2"]
        # a formula without the parameter r has its root at x = 0 for c = 0
        root = params.get("r", 0.0) + width * c
        distance = width * 2.0**_LOG2_DISTANCE_FROM_ROOT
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
    """The formula agrees with ``exp(exp(x - shift)) - exp(exp(r))``, computed by mpmath."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_DOUBLE_EXPONENTIAL_NUMBER).build_candidate(param_values)
    r, d1, d2 = param_values
    shift = (d1 + d2) * c

    def reference(x: mpmath.mpf) -> mpmath.mpf:
        """Return the difference of the 2 double exponentials."""
        return mpmath.exp(mpmath.exp(x - mpmath.mpf(shift))) - mpmath.exp(mpmath.exp(mpmath.mpf(r)))

    # --- act / assert -----------------
    assert_agrees_with_mpmath(candidate, c=c, root=r + shift, reference=reference)


@pytest.mark.parametrize("fraction_of_distance_to_nearer_bound", [0.0, 0.25, -0.25])
@pytest.mark.parametrize(
    "param_values",
    [
        pytest.param((2.0, 1.0, 1e-10, 1e-10), id="nearly-linear"),
        pytest.param((1.01, 0.0, 1.0, 10.0), id="slightly-flat-root"),
        pytest.param((2.0, 0.0, 1.0, 1.0), id="flat-root"),
        pytest.param((16.0, 0.0, 1.0, 1.0), id="very-flat-root"),
        pytest.param((2.0, 1.0, 1e6, 1.0), id="long-flat-left-tail"),
        pytest.param((8.0, 1.0, 1.0, 1.0), id="steep-growth"),
        pytest.param((2.0, 1.0, 10.0, 20.0), id="up-to-the-overflow"),
    ],
)
def test_signed_power_exponential_agrees_with_mpmath(param_values, fraction_of_distance_to_nearer_bound):
    """The formula agrees with the difference of the 2 exponentials of signed powers, computed by mpmath, where ``c``
    moves the root by a fraction of the distance to its nearer bound."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_SIGNED_POWER_EXPONENTIAL_NUMBER).build_candidate(param_values)
    p, z0, d1, d2 = param_values
    c = fraction_of_distance_to_nearer_bound * min(d1, d2) / (d1 + d2)
    root = (d1 + d2) * c

    def reference(x: mpmath.mpf) -> mpmath.mpf:
        """Return ``exp(sign(z)*abs(z)^p) - exp(z0^p)``, with ``z = z0 + x - root``."""
        z = mpmath.mpf(z0) + (x - mpmath.mpf(root))
        return mpmath.exp(mpmath.sign(z) * abs(z) ** mpmath.mpf(p)) - mpmath.exp(mpmath.mpf(z0) ** mpmath.mpf(p))

    # --- act / assert -----------------
    assert_agrees_with_mpmath(candidate, c=c, root=root, reference=reference)


@pytest.mark.parametrize("fraction_of_distance_to_nearer_bound", [0.0, 0.25, -0.25])
@pytest.mark.parametrize(
    "param_values",
    [
        pytest.param((1e-10, 1e-10), id="nearly-linear"),
        pytest.param((0.5, 1.0), id="moderate-interval"),
        pytest.param((0.95, 10.0), id="minimum-inside-the-interval"),
        pytest.param((1e-5, 100.0), id="root-close-to-the-lower-bound"),
        pytest.param((0.95, 141.0), id="up-to-the-overflow"),
    ],
)
def test_self_power_function_agrees_with_mpmath(param_values, fraction_of_distance_to_nearer_bound):
    """The formula agrees with ``y^y - 1``, computed by mpmath, where ``c`` moves the root by a fraction of the
    distance to its nearer bound."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_SELF_POWER_FUNCTION_NUMBER).build_candidate(param_values)
    d1, d2 = param_values
    c = fraction_of_distance_to_nearer_bound * min(d1, d2) / (d1 + d2)
    root = (d1 + d2) * c

    def reference(x: mpmath.mpf) -> mpmath.mpf:
        """Return ``y^y - 1``, with the end ``y = 0`` of the domain at ``x = -1`` for ``c > 0``."""
        if c > 0.0:
            y = (1 + x) / (1 + mpmath.mpf(root))
        else:
            y = 1 + x - mpmath.mpf(root)
        return y**y - 1

    # --- act / assert -----------------
    assert_agrees_with_mpmath(candidate, c=c, root=root, reference=reference)


def test_log_uniform_noise_steps_have_1_absolute_value_per_step_and_change_sign_at_c():
    """On each step, the function has 1 absolute value, and is negative left of ``c`` and positive right of ``c``."""
    # --- arrange ----------------------
    n, decades, c = 10.0, 6.0, 0.23
    candidate = FormulaRegistry.formula_from_number(_LOG_UNIFORM_NOISE_STEPS_NUMBER).build_candidate((n, decades))

    # --- act / assert -----------------
    for k in range(-10, 10):
        xs = [(k + share) / n for share in (0.01, 0.2, 0.5, 0.99)]
        values = [candidate.xc_fun(x, c) for x in xs]
        assert len({abs(value) for value in values}) == 1, k
        assert [value > 0.0 for value in values] == [x > c for x in xs], k


def test_log_uniform_noise_steps_have_log_uniform_absolute_values():
    """Over many steps, ``log10(abs(f))`` fills the range from ``-decades/2`` to ``decades/2`` evenly, and its
    values on neighboring steps are uncorrelated."""
    # --- arrange ----------------------
    n, decades = 10_000.0, 6.0
    candidate = FormulaRegistry.formula_from_number(_LOG_UNIFORM_NOISE_STEPS_NUMBER).build_candidate((n, decades))
    n_bins = 10

    # --- act --------------------------
    log_values = np.array([math.log10(abs(candidate.xc_fun((k + 0.5) / n, 0.0))) for k in range(-10_000, 10_000)])
    counts, _ = np.histogram(log_values, bins=n_bins, range=(-decades / 2.0, decades / 2.0))

    # --- assert -----------------------
    assert counts.sum() == log_values.size
    # each count is about 2,000 with a standard deviation of about 42, so the tolerance is almost 5 of them
    assert counts == pytest.approx(np.full(n_bins, log_values.size / n_bins), abs=200)
    # the correlation of 20,000 independent pairs has a standard deviation of about 0.007, so the limit is 4 of them
    assert abs(np.corrcoef(log_values[:-1], log_values[1:])[0, 1]) < 0.03


@pytest.mark.parametrize("c", [0.0, 0.25, -0.25])
def test_line_with_noise_changes_sign_only_at_its_root_without_additive_noise(c):
    """At every candidate with ``w2 = 0``, the function is 0 at ``x = c``, and has the sign of ``x - c`` elsewhere."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_LINE_WITH_NOISE_NUMBER)
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[1] == 0.0]
    # up to 0.7, so that c + distance and c - distance stay inside [-1, 1] for each c
    distances = np.geomspace(1e-12, 0.7, 60).tolist()

    # --- act / assert -----------------
    assert candidates
    for candidate in candidates:
        assert candidate.xc_fun(c, c) == 0.0, candidate.id
        assert all(candidate.xc_fun(c + distance, c) > 0.0 for distance in distances), candidate.id
        assert all(candidate.xc_fun(c - distance, c) < 0.0 for distance in distances), candidate.id


@pytest.mark.parametrize("w2", [1e-6, 1.0])
def test_line_with_noise_has_uniform_additive_noise(w2):
    """Without multiplicative noise, the function's deviation from the line ``x - c`` is uniform between ``-w2/2`` and
    ``w2/2``."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_LINE_WITH_NOISE_NUMBER).build_candidate((0.0, w2))
    c, n_bins = 0.25, 10
    xs = np.linspace(-1.0, 1.0, 20_000).tolist()

    # --- act --------------------------
    deviations = np.array([candidate.xc_fun(x, c) - (x - c) for x in xs])
    counts, _ = np.histogram(deviations / w2, bins=n_bins, range=(-0.5, 0.5))

    # --- assert -----------------------
    assert counts.sum() == len(xs)
    # each count is about 2,000 with a standard deviation of about 42, so the tolerance is almost 5 standard deviations
    assert counts == pytest.approx(np.full(n_bins, len(xs) / n_bins), abs=200)


def test_line_with_curved_ends_deviates_from_the_line_by_w_and_alpha_times_w_at_the_bounds():
    """At every candidate, f equals ``x - c`` at -1 and 1, lies ``w`` above it at the upper bound, and ``alpha*w`` below
    it at the lower bound."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_LINE_WITH_CURVED_ENDS_NUMBER)
    c = 0.25

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        _, alpha, w, _ = candidate.id.param_values
        deviations = [candidate.xc_fun(x, c) - (x - c) for x in (candidate.a, -1.0, 1.0, candidate.b)]
        assert deviations == pytest.approx([-alpha * w, 0.0, 0.0, w], rel=1e-12, abs=1e-14), candidate.id


@pytest.mark.parametrize("c", [0.0, 0.25, -0.25])
def test_line_with_ripples_agrees_with_mpmath(c):
    """At every candidate, the function agrees with ``(x - c)*exp(w*sin(s*x))``, computed by mpmath from the float64
    value of ``s*x``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_LINE_WITH_RIPPLES_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        w, s = candidate.id.param_values
        for x in (-1.0, -0.3, 0.1, 0.7, 1.0):
            # At a large s, rounding s*x to float64 moves the phase of the sine, so the reference takes the rounded s*x.
            with mpmath.workdps(50):
                expected = float((mpmath.mpf(x) - mpmath.mpf(c)) * mpmath.exp(mpmath.mpf(w) * mpmath.sin(s * x)))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("c", [0.0, 0.25, -0.25])
def test_line_with_ripples_changes_sign_only_at_its_root(c):
    """At every candidate, the function is 0 at ``x = c``, and has the sign of ``x - c`` elsewhere."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_LINE_WITH_RIPPLES_NUMBER)
    # The distances go up to 0.7, so that c + distance and c - distance stay inside [-1, 1] for each c
    distances = np.geomspace(1e-12, 0.7, 60).tolist()

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        assert candidate.xc_fun(c, c) == 0.0, candidate.id
        assert all(candidate.xc_fun(c + distance, c) > 0.0 for distance in distances), candidate.id
        assert all(candidate.xc_fun(c - distance, c) < 0.0 for distance in distances), candidate.id


# ==================================================================================================
#  Tanh - topologist's sine
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 0.4, -1.2])
@pytest.mark.parametrize(
    "param_values",
    [
        pytest.param((10.0, 1.0), id="lowest-s"),
        pytest.param((1e4, 17.0), id="middle-s-and-k"),
        pytest.param((1e8, 512.0), id="highest-s-and-k"),
    ],
)
def test_tanh_topologists_sine_agrees_with_mpmath(param_values, c):
    """`TanhTopologistsSine` agrees with an mpmath evaluation of the formula in its class docstring, around its highest
    root.

    The reference computes the sine's argument ``1/x - c`` in float64, as the formula does, so that both round it the
    same way: next to a root, rounding ``1/x - c`` changes ``g`` by far more than the tolerance of
    `assert_agrees_with_mpmath`.
    """
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_TANH_TOPOLOGISTS_SINE_NUMBER).build_candidate(param_values)
    s, k = param_values
    # the roots of g lie where 1/x - c is a multiple of pi; at every c between -pi/2 and pi/2, the highest root in the
    # interval is the one where 1/x - c is (2*k - 1)*pi
    root = 1.0 / ((2.0 * k - 1.0) * math.pi + c)

    def reference(x: mpmath.mpf) -> mpmath.mpf:
        """Return ``tanh(s*g)``, with ``g = -1`` at ``x = 0``."""
        if x > 0:
            g = mpmath.sin(mpmath.mpf(1.0 / float(x) - c))
        else:
            g = mpmath.mpf(-1)
        return mpmath.tanh(s * g)

    # --- act / assert -----------------
    assert_agrees_with_mpmath(candidate, c=c, root=root, reference=reference)


def test_tanh_topologists_sine_is_flat_away_from_its_roots_at_a_large_s():
    """At ``s = 10^8`` and ``c = 0.3``, the function is exactly 1 or -1 at each of 1000 evenly spaced x-values where
    ``|sin(1/x - c)|`` is at least ``2*10^-7``, so that ``|s*g|`` is at least 20, where tanh rounds to 1 or -1 in
    float64."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_TANH_TOPOLOGISTS_SINE_NUMBER).build_candidate((1e8, 1.0))
    xs = np.linspace(candidate.a, candidate.b, 1001)[1:]

    # --- act / assert -----------------
    for x in xs:
        g = math.sin(1.0 / float(x) - 0.3)
        if abs(g) >= 2e-7:
            assert candidate.xc_fun(float(x), 0.3) == math.copysign(1.0, g), x


# ==================================================================================================
#  Generalized topologist's sine
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 0.4, -1.2])
@pytest.mark.parametrize(
    "param_values",
    [
        pytest.param((0.25, 1.0), id="lowest-p"),
        pytest.param((2.0, 17.0), id="middle-p-and-k"),
        pytest.param((16.0, 512.0), id="highest-p-and-k"),
    ],
)
def test_generalized_topologists_sine_agrees_with_mpmath(param_values, c):
    """`GeneralizedTopologistsSine` agrees with an mpmath evaluation of the formula in its class docstring, around its
    highest root.

    The reference computes the sine's argument ``x^(-p) - c`` in float64, as the formula does, so that both round it the
    same way: next to a root, rounding ``x^(-p) - c`` changes the sine by far more than the tolerance of
    `assert_agrees_with_mpmath`.
    """
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_GENERALIZED_TOPOLOGISTS_SINE_NUMBER).build_candidate(param_values)
    p, k = param_values
    # the roots lie where x^(-p) - c is a multiple of pi; at every c between -pi/2 and pi/2, the highest root in the
    # interval is the one where x^(-p) - c is (2*k - 1)*pi
    root = ((2.0 * k - 1.0) * math.pi + c) ** (-1.0 / p)

    def reference(x: mpmath.mpf) -> mpmath.mpf:
        """Return ``sin(x^(-p) - c)``, and -1 wherever `topologists_sine` returns -1 for the argument ``x^p``."""
        x_to_p = float(x) ** p
        if x_to_p >= 1e-300:
            return mpmath.sin(mpmath.mpf(1.0 / x_to_p - c))
        else:
            return mpmath.mpf(-1)

    # --- act / assert -----------------
    assert_agrees_with_mpmath(candidate, c=c, root=root, reference=reference)
