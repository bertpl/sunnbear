"""Every formula of category 2 gives its expected number of candidates, each changing sign in its interval."""

import pytest

from sunnbear._core.problems.core import FormulaRegistry

# Each entry holds a formula's number and its number of candidates.
#
# - A simple polynomial (2.1) other than `Quintic` (2.1.6) combines every value of its first parameter, a power or a
#   term count, with every value of its second, a weight or a slope. The weights of `LinearPlusEvenPower` (2.1.1) and
#   `LinearPlusSumOfEvenPowers` (2.1.3) come in 2 sweeps, of 31 and 12 values.
# - `Quintic` (2.1.6) has 1 candidate per tuple of its subset grid, so its count is the recipe's `n_tuples`.
# - A named polynomial (2.2) leaves out the parameter tuples with degree 1 that its recipes generate: 1 per formula,
#   except `GegenbauerPolynomial` (2.2.4) and `JacobiPolynomial` (2.2.5), whose subset grids hold 4 and 9 of them.
# - `NearEdgePower` (2.3.3) has 161 candidates whose interval starts at the edge of the power's domain, and 399 whose
#   interval starts near it: the pairs among its 41 powers and 17 distances that put a root inside the interval.
# - `NearPolePower` (2.3.4) sweeps 81 powers at each of 17 distances from the pole to the lower bound, of which 154
#   pairs have no root inside the interval.
# - `FarRootPower` (2.3.6) sweeps 16 powers at each of the 17 distances.
# - `Sine` (2.6.1) has 219 candidates from the sweep of a small ``b`` and 112 from the odd values of a large ``b``; both
#   recipes hold ``b = 1``, which counts once. `InverseSine` (2.6.5) has 1 at ``d = 0`` and 300 from the sweep of ``d``.
# - `PulseWave` (2.7.4) has 81 candidates from the sweep of ``d`` and 76 from the sweep of ``n``, which meet at 1 tuple.
# - `LogPeriodicOscillation` (2.8.8) and `PompeiuFunction` (2.8.9) each have 2 sweeps, which meet at 1 tuple that counts
#   once. The recipes of the other formulas of 2.8 without a subset grid do not meet.
# - A formula with a subset grid has the candidates of its sweeps and the valid tuples of its subset; a tuple that a
#   sweep holds too counts once:
#   - `HyperbolicTangent` (2.4.3): 161 from the sweep of ``b``, and 514 from the subset, 4 of them at ``d = 1``;
#   - `Exponential` (2.5.1): 151 from the sweep of ``b`` at ``a = -b``, and 300 from the subset, 5 of them on the sweep;
#   - `LambertWEquation` (2.5.3): the 279 tuples of its subset that put the root inside the interval;
#   - `GompertzFunction` (2.5.4): the 300 tuples of its subset;
#   - `InverseTangent` (2.6.6): 241 from the sweep of ``b``, and 595 from the subset, 9 of them at ``d = 1``;
#   - `SquareWaveFourierPartialSum` (2.7.5): 96 from the sweep of ``n``, and 412 from the subset, none at ``d = 0``;
#   - `ButterworthFilterGain` (2.7.6): 156 from the sweep of ``n``, and 548 from the subset, 5 of them at ``d = 1/2``;
#   - `ChebyshevFilterGain` (2.7.7): 176 from the sweep of ``n``, 563 from the subset, 5 of them at ``d = 1/2``, and 29
#     within the ripples;
#   - `Smoothstep` (2.7.8): 83 from each of the 2 sweeps of ``b``, and 800 from the subset, 2 of them on the sweep at
#     ``n = 1``;
#   - `WeierstrassFunction` (2.8.1): 26 from the sweep of ``n`` and 60 from the sweep of ``alpha``, which meet at 1
#     tuple, and 250 from the subset, 4 of them on the sweep of ``n`` and 10 on the sweep of ``alpha``;
#   - `TakagiLandsbergFunction` (2.8.3): 34 from the sweep of ``d`` and 19 from the sweep of ``r``, which meet at 1
#     tuple, and 500 from the subset, none on either sweep;
#   - `CantorFunction` (2.8.4): 57 and 33 from the sweeps of ``d`` at ``y0`` = 0 and 1/4, and 250 and 192 from their
#     subsets, 10 and 8 of them on the sweep at the same ``y0``;
#   - `SalemSingularFunction` (2.8.6): 49 from the recipe at ``d = q``, and 250 and 200 from the subsets of small levels
#     and of levels across ``(0, 1)``, which share 3;
#   - `Chirp` (2.8.7): 121 from the sweep of ``beta`` and 41 from the sweep of ``alpha``, which meet at 1 tuple, and 500
#     from the subset, 13 of them on the sweep of ``beta`` and 4 on the sweep of ``alpha``;
#   - `NonAnalyticSmoothFunction` (2.8.10): 111 from the sweep of ``p``, 254 from the sweep of ``d``, and 1000 from the
#     subset, 9 of them at ``p = 2``.
# - A formula of 2.9 has 3 subsets, which share no tuple: 250 tuples with the root right of the activation's origin, 250
#   with it left of the origin, and 100 with it at the origin. `GaussianErrorLinearUnit` (2.9.1), `Swish` (2.9.2) and
#   `Mish` (2.9.5) keep only the tuples whose interval leaves out their 2nd root at ``c = 0``: 116, 142 and 141 of the
#   subset left of the origin.
#   `GaussianErrorLinearUnit` also keeps only 84 of the subset at the origin, because for ``a`` below -38 its value at
#   ``a`` underflows to 0.
# - A formula of 2.10.1 has 2 subsets with the root on the left flank, and the skewed ones 2 more on the right flank;
#   the subsets share no tuple, because each holds the distance toward the density's origin either up to 1 or above
#   it. Each keeps only its valid tuples: those with a level p(r) of at least 2^-1000 and an interval that leaves out
#   the 2nd root. Before the origin, nearly every tuple is valid; past it, the interval holds the 2nd root more often.
# - A formula of 2.10.2 has 2 subsets, which share no tuple: the lower bound on the support's end, d1 = 1, and inside
#   it, d1 < 1. Each keeps only its valid tuples: those with a level p(r) of at least 2^-1000 and an interval that
#   leaves out the 2nd root; with the bound on the end, only those whose density also has no pole there.
# - A formula of 2.10.3 with 2 support ends has subsets with the lower bound on the support's lower end, d1 = 1, and
#   inside it, d1 < 1; the beta density adds 3 named cases and the Irwin-Hall density 1 with the root on an integer,
#   where its polynomial pieces meet. A periodic formula has 2 subsets, with the interval before and past the mode.
#   Each keeps only its valid tuples.
# - A formula of 2.11.1 has 4 subsets, near-linear, body, tail and step, with the root left of the origin, and a
#   skewed one has 4 more with the root right of it. The subsets share no tuple, because the ranges of ``r`` or of the
#   distances of any 2 differ. Each keeps only its valid tuples, with a density of at least 2^-1000 at the root; for the
#   generalized normal and skew normal CDFs the left tail recipe, and for the EMG CDF the right tail recipe, keeps only
#   part of its tuples.
# - A formula of 2.11.2 has 4 subsets: body, lower tail, upper tail and step, in that order. They share no tuple. Each
#   keeps only its valid tuples, with a density of at least 2^-1000 at the root; the step recipes of the log-normal and
#   Weibull CDFs keep only part of their tuples.
# - A formula of 2.11.3 with 2 support ends has 3 subsets, body, tail and step, and a formula on the circle 4,
#   near-linear, body, tail and step. The subsets share no tuple, because the ranges of ``r`` or of the shape parameter
#   of any 2 differ. Each keeps only its valid tuples: those with a density of at least 2^-1000 at the root and an
#   interval inside the support, and for the Irwin-Hall CDF with the root in the lower half.
CANDIDATE_COUNTS = [
    pytest.param((2, 1, 1), 5 * (31 + 12), id="linear_plus_even_power"),
    pytest.param((2, 1, 2), 4 * 43, id="linear_plus_odd_power"),
    pytest.param((2, 1, 3), 4 * (31 + 12), id="linear_plus_sum_of_even_powers"),
    pytest.param((2, 1, 4), 3 * 43, id="linear_plus_sum_of_odd_powers"),
    pytest.param((2, 1, 5), 9 * 25, id="one_sided_linear_plus_power"),
    pytest.param((2, 1, 6), 500, id="quintic"),
    pytest.param((2, 2, 1), 180 - 1, id="chebyshev_first_kind"),
    pytest.param((2, 2, 2), 180 - 1, id="chebyshev_second_kind"),
    pytest.param((2, 2, 3), 180 - 1, id="legendre"),
    pytest.param((2, 2, 4), 500 - 4, id="gegenbauer"),
    pytest.param((2, 2, 5), 1000 - 9, id="jacobi"),
    pytest.param((2, 2, 6), 45 - 1, id="hermite"),
    pytest.param((2, 2, 7), 23 - 1, id="laguerre"),
    pytest.param((2, 2, 8), 12 - 1 + 8 + 5, id="bernoulli"),
    pytest.param((2, 2, 9), 63 - 1, id="wilkinson"),
    pytest.param((2, 2, 10), 20 - 1, id="second_wilkinson"),
    pytest.param((2, 3, 1), 121, id="signed_power_1"),
    pytest.param((2, 3, 2), 121, id="signed_power_2"),
    pytest.param((2, 3, 3), 161 + 399, id="near_edge_power"),
    pytest.param((2, 3, 4), 81 * 17 - 154, id="near_pole_power"),
    pytest.param((2, 3, 5), 121, id="signed_reciprocal_power"),
    pytest.param((2, 3, 6), 16 * 17, id="far_root_power"),
    pytest.param((2, 4, 1), 151, id="hyperbolic_sine"),
    pytest.param((2, 4, 2), 151, id="hyperbolic_cosine"),
    pytest.param((2, 4, 3), 161 + 514 - 4, id="hyperbolic_tangent"),
    pytest.param((2, 4, 4), 161, id="inverse_hyperbolic_sine"),
    pytest.param((2, 4, 5), 150, id="inverse_hyperbolic_cosine"),
    pytest.param((2, 4, 6), 141, id="inverse_hyperbolic_tangent"),
    pytest.param((2, 5, 1), 151 + 300 - 5, id="exponential"),
    pytest.param((2, 5, 2), 150, id="logarithm"),
    pytest.param((2, 5, 3), 279, id="lambert_w_equation"),
    pytest.param((2, 5, 4), 300, id="gompertz_function"),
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
    pytest.param((2, 7, 5), 96 + 412, id="fourier_partial_sum_of_the_square_wave"),
    pytest.param((2, 7, 6), 156 + 548 - 5, id="butterworth_filter_gain"),
    pytest.param((2, 7, 7), 176 + 563 - 5 + 29, id="chebyshev_filter_gain"),
    pytest.param((2, 7, 8), 83 + 83 + 800 - 2, id="smoothstep"),
    pytest.param((2, 8, 1), 26 + 60 + 250 - 1 - 4 - 10, id="weierstrass_function"),
    pytest.param((2, 8, 2), 96 + 60, id="riemann_non_differentiable_function"),
    pytest.param((2, 8, 3), 34 + 19 + 500 - 1, id="takagi_landsberg_function"),
    pytest.param((2, 8, 4), 57 + 33 + 250 + 192 - 10 - 8, id="cantor_function"),
    pytest.param((2, 8, 5), 99 + 26 + 60, id="minkowski_question_mark_function"),
    pytest.param((2, 8, 6), 49 + 250 + 200 - 3, id="salem_singular_function"),
    pytest.param((2, 8, 7), 121 + 41 + 500 - 1 - 13 - 4, id="chirp"),
    pytest.param((2, 8, 8), 131 + 41 - 1, id="log_periodic_oscillation"),
    pytest.param((2, 8, 9), 146 + 121 - 1, id="pompeiu_function"),
    pytest.param((2, 8, 10), 111 + 254 + 1000 - 9, id="non_analytic_smooth_function"),
    pytest.param((2, 8, 11), 213, id="volterra_function"),
    pytest.param((2, 9, 1), 250 + 116 + 84, id="gaussian_error_linear_unit"),
    pytest.param((2, 9, 2), 250 + 142 + 100, id="swish"),
    pytest.param((2, 9, 3), 250 + 250 + 100, id="softplus"),
    pytest.param((2, 9, 4), 250 + 250 + 100, id="exponential_linear_unit"),
    pytest.param((2, 9, 5), 250 + 141 + 100, id="mish"),
    pytest.param((2, 9, 6), 250 + 250 + 100, id="softsign"),
    pytest.param((2, 10, 1, 1), 200 + 150, id="normal_density"),
    pytest.param((2, 10, 1, 2), 200 + 90, id="student_s_t_density"),
    pytest.param((2, 10, 1, 3), 200 + 90, id="cauchy_density"),
    pytest.param((2, 10, 1, 4), 200 + 90, id="logistic_density"),
    pytest.param((2, 10, 1, 5), 200 + 90, id="laplace_density"),
    pytest.param((2, 10, 1, 6), 100 + 51 + 200 + 29, id="gumbel_density"),
    pytest.param((2, 10, 1, 7), 188 + 111, id="generalized_normal_density"),
    pytest.param((2, 10, 1, 8), 135 + 86 + 149 + 27, id="skew_normal_density"),
    pytest.param((2, 10, 1, 9), 166 + 136 + 171 + 53, id="exponentially_modified_gaussian_density"),
    pytest.param((2, 10, 2, 1), 131 + 184, id="gamma_density"),
    pytest.param((2, 10, 2, 2), 83 + 179, id="chi_squared_density"),
    pytest.param((2, 10, 2, 3), 158 + 156, id="log_normal_density"),
    pytest.param((2, 10, 2, 4), 149 + 192, id="weibull_density"),
    pytest.param((2, 10, 2, 5), 158 + 187, id="f_density"),
    pytest.param((2, 10, 2, 6), 206 + 166, id="inverse_gaussian_density"),
    pytest.param((2, 10, 2, 7), 204 + 184, id="inverse_gamma_density"),
    pytest.param((2, 10, 2, 8), 152 + 179, id="log_logistic_density"),
    pytest.param((2, 10, 2, 9), 140 + 179, id="chi_density"),
    pytest.param((2, 10, 3, 1), 88 + 182 + 94 + 94 + 92, id="beta_density"),
    pytest.param((2, 10, 3, 2), 171 + 171, id="von_mises_density"),
    pytest.param((2, 10, 3, 3), 109 + 143, id="logit_normal_density"),
    pytest.param((2, 10, 3, 4), 85 + 84 + 73, id="irwin_hall_density"),
    pytest.param((2, 10, 3, 5), 171 + 171, id="wrapped_cauchy_density"),
    pytest.param((2, 11, 1, 1), 75 + 50 + 75 + 75, id="normal_cdf"),
    pytest.param((2, 11, 1, 2), 100 + 66 + 100 + 100, id="student_s_t_cdf"),
    pytest.param((2, 11, 1, 3), 75 + 50 + 75 + 75, id="cauchy_cdf"),
    pytest.param((2, 11, 1, 4), 75 + 50 + 75 + 75, id="logistic_cdf"),
    pytest.param((2, 11, 1, 5), 75 + 50 + 75 + 75, id="laplace_cdf"),
    pytest.param((2, 11, 1, 6), 75 + 50 + 75 + 75 + 150 + 50 + 75 + 75, id="gumbel_cdf"),
    pytest.param((2, 11, 1, 7), 125 + 83 + 61 + 250, id="generalized_normal_cdf"),
    pytest.param((2, 11, 1, 8), 100 + 66 + 70 + 100 + 100 + 66 + 100 + 100, id="skew_normal_cdf"),
    pytest.param((2, 11, 1, 9), 100 + 66 + 100 + 100 + 100 + 66 + 196 + 100, id="exponentially_modified_gaussian_cdf"),
    pytest.param((2, 11, 2, 1), 31 + 100 + 100 + 140, id="gamma_cdf"),
    pytest.param((2, 11, 2, 2), 30 + 95 + 100 + 125, id="chi_squared_cdf"),
    pytest.param((2, 11, 2, 3), 30 + 86 + 80 + 112, id="log_normal_cdf"),
    pytest.param((2, 11, 2, 4), 31 + 100 + 63 + 118, id="weibull_cdf"),
    pytest.param((2, 11, 2, 5), 41 + 120 + 120 + 127, id="f_cdf"),
    pytest.param((2, 11, 2, 6), 30 + 81 + 80 + 121, id="inverse_gaussian_cdf"),
    pytest.param((2, 11, 2, 7), 31 + 100 + 100 + 125, id="inverse_gamma_cdf"),
    pytest.param((2, 11, 2, 8), 31 + 100 + 100 + 121, id="log_logistic_cdf"),
    pytest.param((2, 11, 2, 9), 30 + 100 + 100 + 121, id="chi_cdf"),
    pytest.param((2, 11, 3, 1), 75 + 142 + 146, id="beta_cdf"),
    pytest.param((2, 11, 3, 2), 150 + 75 + 108 + 101, id="von_mises_cdf"),
    pytest.param((2, 11, 3, 3), 75 + 123 + 108, id="logit_normal_cdf"),
    pytest.param((2, 11, 3, 4), 59 + 150 + 108, id="irwin_hall_cdf"),
    pytest.param((2, 11, 3, 5), 150 + 75 + 108 + 101, id="wrapped_cauchy_cdf"),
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
