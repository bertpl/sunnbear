"""These tests cover what the formulas of steps and waves add to the plain functions:

- the jumps of `HeavisideStep`, `FloorFunction` and `PulseWave`, where ``c`` moves them and where the functions take
  no value 0; `follows_effect_of_c` cannot judge these 3, because they are constant between jumps;
- the sign changes of `SawtoothWave`, `PulseWave`, `RectifiedSineWave` and `SawtoothWaveFourierPartialSum`;
- `TriangleWave` against mpmath, its sign changes next to its roots, and its values at the floats around the 1st root;
- the sums of `SquareWaveFourierPartialSum` and `SawtoothWaveFourierPartialSum` against mpmath;
- the 1 root of `SquareWaveFourierPartialSum` at ``d = 0``;
- `SawtoothWaveFourierPartialSum` at the floats next to a triple root;
- `ButterworthFilterGain` and `ChebyshevFilterGain` against mpmath, and their form beyond the cutoff, which never
  overflows;
- `RectifiedSineWave` at the floats next to its 1st root right of 0;
- the Bernstein form of `Smoothstep` against mpmath, and its symmetry.
"""

import itertools
import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.piecewise_constant_formulas import PIECEWISE_CONSTANT_FORMULA_NUMBERS

# mpmath computes the reference values with this many decimal digits.
MPMATH_DIGITS = 50


# ==================================================================================================
#  Jumps
# ==================================================================================================
# Each entry holds a formula's number and 2 functions of the candidate's parameter values:
# - the position of the jump that ``c`` moves, also a function of ``c``: the step of `HeavisideStep`, the step of
#   `FloorFunction` at which the sign changes, and the up-jump of `PulseWave` at 0;
# - the largest ``abs(c)`` that the test uses, within every candidate's c-range: the pulse wave's c-range is about
#   ``d/2`` wide on each side, the others' are wider than 0.3.
JUMP_POSITIONS = [
    pytest.param((2, 12, 1), lambda param_values, c: c, lambda param_values: 0.3, id="heaviside_step"),
    pytest.param(
        (2, 12, 2), lambda param_values, c: param_values[0] * c, lambda param_values: 0.3, id="floor_function"
    ),
    pytest.param((2, 12, 4), lambda param_values, c: c, lambda param_values: 0.25 * param_values[1], id="pulse_wave"),
]


@pytest.mark.parametrize("formula_number, jump_position, max_abs_c_of", JUMP_POSITIONS)
def test_c_moves_the_jump_and_the_function_takes_no_value_0_beside_it(formula_number, jump_position, max_abs_c_of):
    """At several ``c`` within every candidate's c-range, the function jumps from negative to positive at the jump's
    position for that ``c``: it is negative at the float below that position and positive at the float above it, and
    not 0 at the position itself."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        param_values = candidate.id.param_values
        max_abs_c = max_abs_c_of(param_values)
        for c in (-max_abs_c, 0.0, max_abs_c):
            x_jump = jump_position(param_values, c)
            assert candidate.xc_fun(math.nextafter(x_jump, -math.inf), c) < 0.0, (candidate.id, c)
            assert candidate.xc_fun(math.nextafter(x_jump, math.inf), c) > 0.0, (candidate.id, c)
            assert candidate.xc_fun(x_jump, c) != 0.0, (candidate.id, c)


def test_the_jump_test_covers_exactly_the_piecewise_constant_formulas():
    """`JUMP_POSITIONS` holds exactly the formulas of `PIECEWISE_CONSTANT_FORMULA_NUMBERS`, whose effect of ``c`` the
    catalog's test of how a formula applies ``c`` skips."""
    # --- act --------------------------
    formula_numbers = {param.values[0] for param in JUMP_POSITIONS}

    # --- assert -----------------------
    assert formula_numbers == PIECEWISE_CONSTANT_FORMULA_NUMBERS


def _x_values_between_sign_changes_of_the_pulse_wave(candidate, n):
    """Return the pulse wave's x-values in the middle of each low and high part of its interval, at ``c = 0``."""
    d = candidate.id.param_values[1]
    return [candidate.a, *(k + offset for k in range(n) for offset in (0.5 * d, 0.5 * (1.0 + d))), candidate.b]


def _n_sign_changes_of_the_rectified_sine_wave(w, n, d):
    """Return the rectified sine wave's number of sign changes at ``c = 0``, in its full-wave or half-wave form."""
    if w == 1.0:
        return 4 * n + 3
    else:
        return 2 * n + 1


def _n_sign_changes_of_the_fourier_partial_sum_of_the_sawtooth_wave(n, m, d, d2):
    """Return the number of climbs and falling lines in the interval of the sawtooth wave's Fourier partial sum."""
    if d2 < 0.5:
        return 2 * m + 1
    else:
        return 2 * m - 1


def _x_values_between_sign_changes_of_the_fourier_partial_sum_of_the_sawtooth_wave(candidate, m):
    """Return the bounds of the sawtooth wave's Fourier partial sum and, between them, the extrema at the 2 ends of each
    climb, at ``c = 0``."""
    n = candidate.id.param_values[0]
    climb_ends = [k + side / (2.0 * n + 2.0) for k in range(m + 1) for side in (-1.0, 1.0)]
    return [candidate.a, *(x for x in climb_ends if candidate.a < x < candidate.b), candidate.b]


# Each entry holds:
#
# - a formula's number;
# - the name of the parameter that sets the number of waves in the interval;
# - the formula's number of sign changes at ``c = 0``, as a function of its parameters;
# - x-values between each sign change and the next, as a function of the candidate and the value of the named parameter.
#
# These x-values are:
#
# - for the sawtooth wave, each root plus and minus 1/4;
# - for the pulse wave, the middle of each high and low part;
# - for the rectified sine wave, the kinks and the crests;
# - for the sawtooth wave's Fourier partial sum, the bounds and the 2 ends of each climb.
SIGN_CHANGES = [
    pytest.param(
        (2, 12, 3),
        "n",
        lambda n: 4 * n + 1,
        lambda candidate, n: [k + offset for k in range(-n, n + 1) for offset in (-0.25, 0.25)],
        id="sawtooth_wave",
    ),
    pytest.param(
        (2, 12, 4), "n", lambda n, d: 2 * n + 1, _x_values_between_sign_changes_of_the_pulse_wave, id="pulse_wave"
    ),
    pytest.param(
        (2, 12, 6),
        "n",
        _n_sign_changes_of_the_rectified_sine_wave,
        lambda candidate, n: [0.5 * math.pi * k for k in range(-2, 4 * n + 2)],
        id="rectified_sine_wave",
    ),
    pytest.param(
        (2, 12, 8),
        "m",
        _n_sign_changes_of_the_fourier_partial_sum_of_the_sawtooth_wave,
        _x_values_between_sign_changes_of_the_fourier_partial_sum_of_the_sawtooth_wave,
        id="fourier_partial_sum_of_the_sawtooth_wave",
    ),
]


@pytest.mark.parametrize(
    "formula_number, wave_count_param_name, n_sign_changes, x_values_between_sign_changes", SIGN_CHANGES
)
def test_waves_change_sign_as_often_as_their_docstrings_say(
    formula_number, wave_count_param_name, n_sign_changes, x_values_between_sign_changes
):
    """At ``c = 0``, each wave changes sign as often as its docstring says:

    - `SawtoothWave` changes sign ``4*n + 1`` times, at its roots and its jumps;
    - `PulseWave` changes sign ``2*n + 1`` times, at its jumps;
    - `RectifiedSineWave` changes sign at its roots: ``2*n + 1`` times in the half-wave form, and ``4*n + 3`` times in
      the full-wave form;
    - `SawtoothWaveFourierPartialSum` changes sign on each climb and each falling line of its interval: ``2*m + 1``
      times if the interval holds the climbs at 0 and at ``m``, and otherwise ``2*m - 1`` times.

    The ripples of `SawtoothWaveFourierPartialSum` can add further sign changes, which the test does not count.

    The test covers the candidates with ``n``, or ``m`` for `SawtoothWaveFourierPartialSum`, up to 64, which keeps it
    fast.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    i_wave_count_param = formula.param_names.index(wave_count_param_name)
    candidates = [
        candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[i_wave_count_param] <= 64
    ]

    # --- act / assert -----------------
    for candidate in candidates:
        wave_count_param_value = int(candidate.id.param_values[i_wave_count_param])
        x_values = x_values_between_sign_changes(candidate, wave_count_param_value)
        signs = [math.copysign(1.0, candidate.xc_fun(x, 0.0)) for x in x_values]
        n_changes = sum(1 for sign_before, sign_after in itertools.pairwise(signs) if sign_before != sign_after)
        assert n_changes == n_sign_changes(*candidate.id.param_values), candidate.id


# ==================================================================================================
#  Triangle wave
# ==================================================================================================
def test_triangle_wave_agrees_with_mpmath():
    """At ``c = 0``, every candidate of `TriangleWave` agrees to within 1e-15 with mpmath's value of
    ``(2/pi)*asin(cos(pi*x)) - d``, whose 1st term is another form of the triangle wave."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 12, 5))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d, b = candidate.id.param_values
        for x in (0.0, 0.03 * b, 0.41 * b, 0.77 * b, b):
            with mpmath.workdps(MPMATH_DIGITS):
                wave = 2 / mpmath.pi * mpmath.asin(mpmath.cos(mpmath.pi * mpmath.mpf(x)))
                expected = float(wave - mpmath.mpf(d))
            assert candidate.xc_fun(x, 0.0) == pytest.approx(expected, rel=0.0, abs=1e-15), (candidate.id, x)


def test_triangle_wave_changes_sign_at_a_root_on_each_line():
    """At ``c = 0``, `TriangleWave` crosses 0 on each side of each of its maxima, at the distance ``(1 - d)/2``: it is
    positive toward the maximum and negative away from it.

    The test covers only the first 2 and the last 2 maxima on each candidate's interval, because a wide interval holds
    millions of them. Its x-values lie ``10^-6`` from each root, because the floats near the largest ``b`` lie about
    ``10^-7`` apart.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 12, 5))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d, b = candidate.id.param_values
        x_last_maximum = 2 * math.floor(0.5 * b)
        distance_to_root = 0.5 * (1.0 - d)
        for x_maximum in {0, min(2, x_last_maximum), max(0, x_last_maximum - 2), x_last_maximum}:
            for side in (-1.0, 1.0):
                x_on_maximum_side_of_root = x_maximum + side * (distance_to_root - 1e-6)
                x_on_minimum_side_of_root = x_maximum + side * (distance_to_root + 1e-6)
                assert candidate.xc_fun(x_on_maximum_side_of_root, 0.0) > 0.0, (candidate.id, x_on_maximum_side_of_root)
                assert candidate.xc_fun(x_on_minimum_side_of_root, 0.0) < 0.0, (candidate.id, x_on_minimum_side_of_root)


@pytest.mark.parametrize("d", [-0.9, -0.5, 0.0, 0.5, 0.8, 0.9])
def test_triangle_wave_is_0_on_at_most_1_float_at_its_first_root(d):
    """At ``c = 0``, `TriangleWave` is exactly 0 on at most 1 of the floats around its 1st root, ``(1 - d)/2``.

    Subtracting ``d`` last would round the wave, and make the function 0 on several neighboring floats at a level close
    to 1.
    """
    # --- arrange ----------------------
    triangle_wave = FormulaRegistry.formula_from_number((2, 12, 5)).bind_xc_fun((d, 1.0))
    root = 0.5 * (1.0 - d)
    x_values = [root + i * math.ulp(root) for i in range(-100, 101)]

    # --- act --------------------------
    n_zeros = sum(1 for x in x_values if triangle_wave(x, 0.0) == 0.0)

    # --- assert -----------------------
    assert n_zeros <= 1


# ==================================================================================================
#  Rectified sine wave
# ==================================================================================================
def test_rectified_sine_wave_changes_sign_within_a_few_floats_of_its_first_root_right_of_0():
    """At ``c = 0``, every candidate of `RectifiedSineWave` is negative 4 floats below its root ``asin(d)``, on the rise
    of the hump right of 0, and positive 4 floats above it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 12, 6))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        _, _, d = candidate.id.param_values
        root = math.asin(d)
        assert candidate.xc_fun(math.nextafter(root, -math.inf, steps=4), 0.0) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, math.inf, steps=4), 0.0) > 0.0, candidate.id


# ==================================================================================================
#  Fourier partial sums of the square wave and the sawtooth wave
# ==================================================================================================
# Each entry holds:
#
# - a formula's number;
# - the values of the parameters that follow ``n``, with the level at 0;
# - the formula's partial sum computed by mpmath, as a function of an `mpmath.mpf` value ``x`` and the number of terms
#   ``n``;
# - x-values.
#
# The sawtooth wave's x-values lie around integers, up to the largest ``m`` of its recipes, and around half-integers.
# Around a half-integer, the formula computes the sum in 1 of 2 ways, and the test covers both ways for an even and for
# an odd ``n``.
MPMATH_FOURIER_PARTIAL_SUMS = [
    pytest.param(
        (2, 12, 7),
        (0.0,),
        lambda x, n: (
            4 / mpmath.pi * mpmath.fsum(mpmath.sin((2 * k + 1) * mpmath.pi * x) / (2 * k + 1) for k in range(n))
        ),
        (-0.4, -0.01, 1e-6, 0.03, 0.25, 0.5),
        id="square_wave",
    ),
    pytest.param(
        (2, 12, 8),
        (1.0, 0.0, 0.25),
        lambda x, n: 2 / mpmath.pi * mpmath.fsum(mpmath.sin(2 * mpmath.pi * k * x) / k for k in range(1, n + 1)),
        (
            *(-0.2, -1e-9, 0.01, 0.3, 0.5 - 1e-9, 0.5004, 0.54, 1.0 + 1e-6, 1.2),
            *(2.0**30 + offset for offset in (-0.2, 2.0**-20, 0.3, 0.5 - 2.0**-20)),
        ),
        id="sawtooth_wave",
    ),
]


@pytest.mark.parametrize("formula_number, params_after_n, mpmath_sum, x_values", MPMATH_FOURIER_PARTIAL_SUMS)
@pytest.mark.parametrize("n", [1, 7, 64, 1024])
def test_fourier_partial_sum_agrees_with_mpmath(formula_number, params_after_n, mpmath_sum, x_values, n):
    """At the level 0, the formula agrees with its partial sum computed by mpmath, to within a relative 1e-12."""
    # --- arrange ----------------------
    partial_sum = FormulaRegistry.formula_from_number(formula_number).bind_xc_fun((float(n), *params_after_n))

    # --- act / assert -----------------
    for x in x_values:
        with mpmath.workdps(MPMATH_DIGITS):
            expected = float(mpmath_sum(mpmath.mpf(x), n))
        assert partial_sum(x, 0.0) == pytest.approx(expected, rel=1e-12, abs=0.0), x


def test_fourier_partial_sum_of_the_square_wave_at_level_0_has_1_root():
    """At ``d = 0`` and ``c = 0``, every candidate of `SquareWaveFourierPartialSum` is negative on ``[-1/2, 0)`` and
    positive on ``(0, 1/2]``, at x-values 0.005 apart, so its 1 root lies at 0."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 12, 7))
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[1] == 0.0]
    x_values = [0.005 * i for i in range(1, 101)]

    # --- act / assert -----------------
    assert len(candidates) == 96
    for candidate in candidates:
        assert all(candidate.xc_fun(x, 0.0) > 0.0 for x in x_values), candidate.id
        assert all(candidate.xc_fun(-x, 0.0) < 0.0 for x in x_values), candidate.id


def test_fourier_partial_sum_of_the_sawtooth_wave_changes_sign_between_the_floats_next_to_its_triple_root():
    """At ``d = 0`` and each even ``n`` of the recipes, `SawtoothWaveFourierPartialSum` is positive at the 3 floats
    below its triple root ``x = 1/2 + c`` and negative at the 3 floats above it, so the function is not 0 on a band
    around the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 12, 8))
    n_values = {candidate.id.param_values[0] for candidate in formula.build_all_candidates()}
    even_n_values = sorted(n for n in n_values if n % 2 == 0)

    # --- act / assert -----------------
    assert max(even_n_values) == 4096
    for n in even_n_values:
        partial_sum = formula.bind_xc_fun((n, 1.0, 0.0, 0.25))
        for c in (0.0, 0.01):
            for n_floats in (1, 2, 3):
                x_below_root = math.nextafter(0.5 + c, -math.inf, steps=n_floats)
                x_above_root = math.nextafter(0.5 + c, math.inf, steps=n_floats)
                assert partial_sum(x_below_root, c) > 0.0, (n, c, n_floats)
                assert partial_sum(x_above_root, c) < 0.0, (n, c, n_floats)


# ==================================================================================================
#  Filter gains
# ==================================================================================================
# Each entry holds a formula's number and its gain computed by mpmath, as a function of an `mpmath.mpf` value ``u``
# and the order ``n``.
MPMATH_GAINS = [
    pytest.param((2, 12, 9), lambda u, n: 1 / mpmath.sqrt(1 + u ** (2 * n)), id="butterworth_filter_gain"),
    pytest.param((2, 12, 10), lambda u, n: 1 / mpmath.sqrt(1 + mpmath.chebyt(n, u) ** 2), id="chebyshev_filter_gain"),
]


@pytest.mark.parametrize("formula_number, mpmath_gain", MPMATH_GAINS)
@pytest.mark.parametrize("n", [1, 2, 5, 16, 64])
def test_filter_gain_agrees_with_mpmath(formula_number, mpmath_gain, n):
    """On both sides of the cutoff, the filter gain at the level 0 agrees with mpmath's gain to within a relative
    1e-12."""
    # --- arrange ----------------------
    gain = FormulaRegistry.formula_from_number(formula_number).bind_xc_fun((float(n), 0.0))

    # --- act / assert -----------------
    for u in (0.0, 0.3, 0.9, 1.0 - 1e-9, 1.0, 1.0 + 1e-9, 1.001, 1.1, 1.5, 2.0):
        with mpmath.workdps(MPMATH_DIGITS):
            expected = float(mpmath_gain(mpmath.mpf(u), n))
        assert gain(u, 0.0) == pytest.approx(expected, rel=1e-12, abs=0.0), u


@pytest.mark.parametrize("formula_number", [(2, 12, 9), (2, 12, 10)])
def test_filter_gain_is_minus_d_far_beyond_the_cutoff_at_its_highest_order(formula_number):
    """At the highest order among its candidates, the filter gain is exactly ``-d`` at the upper bound, where
    ``u^(2*n)`` or ``T_n(u)`` overflows in float64."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidate = max(formula.build_all_candidates(), key=lambda candidate: candidate.id.param_values[0])

    # --- act --------------------------
    value = candidate.xc_fun(2.0, 0.0)

    # --- assert -----------------------
    assert value == -candidate.id.param_values[1]


# ==================================================================================================
#  Smoothstep
# ==================================================================================================
def test_smoothstep_agrees_with_mpmath():
    """At every order of the recipes, the Bernstein form of `Smoothstep` at the level 0 agrees with mpmath's
    regularized incomplete beta function ``I_t(n + 1, n + 1)``, which equals the generalized smoothstep ``S_n(t)`` of
    order ``n``, to within a relative 1e-10.

    The tolerance covers the rounding of the binomial coefficients, which the formula computes from ``lgamma``, with a
    margin for Linux, whose ``lgamma`` rounds differently than macOS's. A value of ``S_n`` that underflows in float64
    is compared with an absolute tolerance of 1e-300.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 12, 11))
    orders = sorted({candidate.id.param_values[0] for candidate in formula.build_all_candidates()})

    # --- act / assert -----------------
    for n in orders:
        smoothstep_n = formula.bind_xc_fun((n, 4.0, 0.0))
        for x in (1e-6 - 0.5, -0.4, -0.25, -0.05, 0.0, 0.2, 0.45, 0.499):
            # At c = 0, the formula's argument t is the float x + 1/2.
            t = x + 0.5
            with mpmath.workdps(MPMATH_DIGITS):
                expected = float(mpmath.betainc(n + 1, n + 1, 0, mpmath.mpf(t), regularized=True))
            assert smoothstep_n(x, 0.0) == pytest.approx(expected, rel=1e-10, abs=1e-300), (n, x)


@pytest.mark.parametrize("n", [1, 16, 1024])
def test_smoothstep_is_symmetric_about_its_middle(n):
    """``S_n(1 - t) = 1 - S_n(t)`` to within 1e-12 at each order of the parametrization, so the sum of the Bernstein
    form keeps its precision at a high order."""
    # --- arrange ----------------------
    smoothstep_n = FormulaRegistry.formula_from_number((2, 12, 11)).bind_xc_fun((float(n), 4.0, 0.0))

    # --- act / assert -----------------
    for t in (0.01, 0.2, 0.45, 0.49):
        assert smoothstep_n(t - 0.5, 0.0) + smoothstep_n(0.5 - t, 0.0) == pytest.approx(1.0, abs=1e-12), t
