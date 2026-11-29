"""Every formula of category 2 gives its expected number of candidates, each changing sign in its interval."""

import pytest

from sunnbear._core.problems.core import FormulaRegistry

# Each entry holds a formula's number and its number of candidates.
#
# - A simple polynomial (2.1) combines every value of its first parameter, a power or a term count, with every value of
#   its second, a weight or a slope.
# - `NearEdgePower` (2.3.3) has 81 candidates whose interval starts at the edge of the power's domain, and 63 whose
#   interval starts near it.
# - `NearPolePower` (2.3.4) sweeps 81 powers at each of 6 distances from the pole to the lower bound, of which 63 pairs
#   have no root inside the interval.
# - `Sine` (2.6.1) has 219 candidates from the sweep of a small ``b`` and 112 from the odd values of a large ``b``; both
#   recipes hold ``b = 1``, which counts once. `InverseSine` (2.6.5) has 1 at ``d = 0`` and 300 from the sweep of ``d``.
# - `PulseWave` (2.7.4) has 81 candidates from the sweep of ``d`` and 76 from the sweep of ``n``, which meet at 1 tuple.
#   `SquareWaveFourierPartialSum` (2.7.5) has 96 candidates from the sweep of ``n`` and 99 from the sweep of ``d``,
#   which do not meet.
# - In a formula of 2.8, a tuple common to several recipes counts once:
#   - `WeierstrassFunction` (2.8.1): 26 from each of 2 sweeps of ``n`` and 60 from the sweep of ``alpha``, which meets
#     each of them;
#   - `TakagiLandsbergFunction` (2.8.3): 41, 80, 19 and 34 from its 4 recipes, which all meet at 1 tuple;
#   - `SalemSingularFunction` (2.8.6): 49, 59, 19 and 49 from its 4 recipes; the sweep of ``d`` at ``q = 0.1`` meets the
#     sweep of ``q`` and the recipe at ``d = q``;
#   - `Chirp` (2.8.7), `LogPeriodicOscillation` (2.8.8) and `PompeiuFunction` (2.8.9): 2 sweeps each, which meet.
#   The recipes of the other formulas of 2.8 without a subset grid do not meet.
# - A formula with a subset grid has the candidates of its sweeps and the valid tuples of its subset, of which those
#   that a sweep holds too count once:
#   - `HyperbolicTangent` (2.4.3): 161 from the sweep of ``b``, and 514 from the subset, 4 of them at ``d = 1``;
#   - `InverseTangent` (2.6.6): 241 from the sweep of ``b``, and 595 from the subset, 9 of them at ``d = 1``;
#   - `ButterworthFilterGain` (2.7.6): 156 from the sweep of ``n``, and 548 from the subset, 5 of them at ``d = 1/2``;
#   - `ChebyshevFilterGain` (2.7.7): 176 from the sweep of ``n``, 563 from the subset, 5 of them at ``d = 1/2``, and 29
#     within the ripples;
#   - `Smoothstep` (2.7.8): 83 from each of the 2 sweeps of ``b``, and 800 from the subset, 2 of them on the sweep at
#     ``n = 1``;
#   - `NonAnalyticSmoothFunction` (2.8.10): 111 from the sweep of ``p``, 254 from the sweep of ``d``, and 1000 from the
#     subset, 9 of them at ``p = 2``.
CANDIDATE_COUNTS = [
    pytest.param((2, 1, 1), 1, id="linear"),
    pytest.param((2, 1, 2), 5 * 31, id="linear_plus_even_power"),
    pytest.param((2, 1, 3), 4 * 43, id="linear_plus_odd_power"),
    pytest.param((2, 1, 4), 4 * 31, id="linear_plus_sum_of_even_powers"),
    pytest.param((2, 1, 5), 3 * 43, id="linear_plus_sum_of_odd_powers"),
    pytest.param((2, 1, 6), 9 * 25, id="one_sided_linear_plus_power"),
    pytest.param((2, 2, 1), 180, id="chebyshev_first_kind"),
    pytest.param((2, 2, 2), 180, id="chebyshev_second_kind"),
    pytest.param((2, 2, 3), 180, id="legendre"),
    pytest.param((2, 2, 4), 60 * 13, id="gegenbauer"),
    pytest.param((2, 2, 5), 14 * 10 * 10, id="jacobi"),
    pytest.param((2, 2, 6), 45, id="hermite"),
    pytest.param((2, 2, 7), 23, id="laguerre"),
    pytest.param((2, 2, 8), 12 + 8 + 5, id="bernoulli"),
    pytest.param((2, 2, 9), 63, id="wilkinson"),
    pytest.param((2, 2, 10), 20, id="second_wilkinson"),
    pytest.param((2, 3, 1), 121, id="signed_power_1"),
    pytest.param((2, 3, 2), 121, id="signed_power_2"),
    pytest.param((2, 3, 3), 81 + 63, id="near_edge_power"),
    pytest.param((2, 3, 4), 81 * 6 - 63, id="near_pole_power"),
    pytest.param((2, 3, 5), 61, id="signed_reciprocal_power"),
    pytest.param((2, 4, 1), 151, id="hyperbolic_sine"),
    pytest.param((2, 4, 2), 151, id="hyperbolic_cosine"),
    pytest.param((2, 4, 3), 161 + 514 - 4, id="hyperbolic_tangent"),
    pytest.param((2, 4, 4), 161, id="inverse_hyperbolic_sine"),
    pytest.param((2, 4, 5), 150, id="inverse_hyperbolic_cosine"),
    pytest.param((2, 4, 6), 141, id="inverse_hyperbolic_tangent"),
    pytest.param((2, 5, 1), 151, id="exponential"),
    pytest.param((2, 5, 2), 150, id="logarithm"),
    pytest.param((2, 6, 1), 219 + 112 - 1, id="sine"),
    pytest.param((2, 6, 2), 301, id="cosine"),
    pytest.param((2, 6, 3), 300, id="tangent_between_poles"),
    pytest.param((2, 6, 4), 264, id="tangent_across_poles"),
    pytest.param((2, 6, 5), 1 + 300, id="inverse_sine"),
    pytest.param((2, 6, 6), 241 + 595 - 9, id="inverse_tangent"),
    pytest.param((2, 7, 1), 151, id="heaviside_step"),
    pytest.param((2, 7, 2), 186, id="floor_function"),
    pytest.param((2, 7, 3), 176, id="sawtooth_wave"),
    pytest.param((2, 7, 4), 81 + 76 - 1, id="pulse_wave"),
    pytest.param((2, 7, 5), 96 + 99, id="fourier_partial_sum_of_the_square_wave"),
    pytest.param((2, 7, 6), 156 + 548 - 5, id="butterworth_filter_gain"),
    pytest.param((2, 7, 7), 176 + 563 - 5 + 29, id="chebyshev_filter_gain"),
    pytest.param((2, 7, 8), 83 + 83 + 800 - 2, id="smoothstep"),
    pytest.param((2, 8, 1), 26 + 60 + 26 - 2, id="weierstrass_function"),
    pytest.param((2, 8, 2), 96 + 60, id="riemann_non_differentiable_function"),
    pytest.param((2, 8, 3), 41 + 80 + 19 + 34 - 3, id="takagi_landsberg_function"),
    pytest.param((2, 8, 4), 25 + 57 + 33, id="cantor_function"),
    pytest.param((2, 8, 5), 99 + 26 + 60, id="minkowski_question_mark_function"),
    pytest.param((2, 8, 6), 49 + 59 + 19 + 49 - 2, id="salem_singular_function"),
    pytest.param((2, 8, 7), 121 + 41 - 1, id="chirp"),
    pytest.param((2, 8, 8), 131 + 41 - 1, id="log_periodic_oscillation"),
    pytest.param((2, 8, 9), 146 + 121 - 1, id="pompeiu_function"),
    pytest.param((2, 8, 10), 111 + 254 + 1000 - 9, id="non_analytic_smooth_function"),
    pytest.param((2, 8, 11), 213, id="volterra_function"),
]


def test_the_parametrization_names_every_formula_of_category_2():
    """`CANDIDATE_COUNTS` names exactly the formulas of category 2."""
    # --- act --------------------------
    formula_numbers_in_category = {formula.number for formula in FormulaRegistry.formulas() if formula.number[0] == 2}

    # --- assert -----------------------
    assert {param.values[0] for param in CANDIDATE_COUNTS} == formula_numbers_in_category


@pytest.mark.parametrize("formula_number, n_candidates", CANDIDATE_COUNTS)
def test_every_formula_gives_its_number_of_candidates_with_opposite_signs_at_the_bounds(formula_number, n_candidates):
    """A formula gives its expected number of candidates, and at ``c = 0`` each candidate is negative at one bound of
    its interval and positive at the other."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act --------------------------
    candidates = formula.build_all_candidates()

    # --- assert -----------------------
    assert len(candidates) == n_candidates
    for candidate in candidates:
        value_at_a, value_at_b = candidate.xc_fun(candidate.a, 0.0), candidate.xc_fun(candidate.b, 0.0)
        assert min(value_at_a, value_at_b) < 0.0 < max(value_at_a, value_at_b), candidate.id
