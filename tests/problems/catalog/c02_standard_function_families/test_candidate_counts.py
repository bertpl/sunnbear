"""Every formula of category 2 gives about its expected number of candidates, each changing sign in its interval."""

import math

import pytest

from sunnbear._core.problems.core import CandidateTestProblem, FormulaRegistry

# Each entry holds a formula's number and its number of candidates: the tuples of its recipes that meet the formula's
# conditions, each counted once. The numbers hold for the settings with which the tests pick the tuples of a subset grid
# (`tests/conftest.py`), so they differ from those of the catalog.
#
# max-div can pick a few other tuples on another platform, so the test allows a difference of `_COUNT_TOLERANCE`.
_COUNT_TOLERANCE = 5
CANDIDATE_COUNTS = [
    pytest.param((2, 1, 1, 1), 313, id="linear_plus_even_power"),
    pytest.param((2, 1, 1, 2), 172, id="linear_plus_odd_power"),
    pytest.param((2, 1, 1, 3), 172, id="linear_plus_sum_of_even_powers"),
    pytest.param((2, 1, 1, 4), 129, id="linear_plus_sum_of_odd_powers"),
    pytest.param((2, 1, 1, 5), 225, id="one_sided_linear_plus_power"),
    pytest.param((2, 1, 1, 6), 150, id="quintic"),
    pytest.param((2, 1, 2, 1), 179, id="chebyshev_1st_kind"),
    pytest.param((2, 1, 2, 2), 179, id="chebyshev_2nd_kind"),
    pytest.param((2, 1, 2, 3), 179, id="legendre"),
    pytest.param((2, 1, 2, 4), 492, id="gegenbauer"),
    pytest.param((2, 1, 2, 5), 492, id="jacobi"),
    pytest.param((2, 1, 2, 6), 44, id="hermite"),
    pytest.param((2, 1, 2, 7), 22, id="laguerre"),
    pytest.param((2, 1, 2, 8), 24, id="bernoulli"),
    pytest.param((2, 1, 2, 9), 62, id="wilkinson"),
    pytest.param((2, 1, 2, 10), 19, id="second_wilkinson"),
    pytest.param((2, 1, 2, 11), 494, id="associated_legendre"),
    pytest.param((2, 1, 2, 12), 403, id="generalized_laguerre"),
    pytest.param((2, 1, 2, 13), 476, id="euler"),
    pytest.param((2, 2, 1), 434, id="secular_equation"),
    pytest.param((2, 2, 2), 298, id="rational_chebyshev_function"),
    pytest.param((2, 2, 3), 440, id="serpentine_curve"),
    pytest.param((2, 2, 4), 300, id="runges_function"),
    pytest.param((2, 2, 5), 528, id="hyperbola"),
    pytest.param((2, 3, 1), 241, id="signed_power_1"),
    pytest.param((2, 3, 2), 241, id="signed_power_2"),
    pytest.param((2, 3, 3), 370, id="near_edge_power"),
    pytest.param((2, 3, 4), 485, id="near_pole_power"),
    pytest.param((2, 3, 5), 121, id="signed_reciprocal_power"),
    pytest.param((2, 3, 6), 285, id="far_root_reciprocal_power"),
    pytest.param((2, 3, 7), 311, id="far_edge_power"),
    pytest.param((2, 4, 1), 447, id="exponential"),
    pytest.param((2, 4, 2), 150, id="logarithm"),
    pytest.param((2, 4, 3), 361, id="lambert_w_equation"),
    pytest.param((2, 4, 4), 300, id="gompertz_function"),
    pytest.param((2, 4, 5), 160, id="binary_entropy_function"),
    pytest.param((2, 4, 6), 431, id="lambert_w_function"),
    pytest.param((2, 5, 1), 221, id="sine"),
    pytest.param((2, 5, 2), 201, id="cosine"),
    pytest.param((2, 5, 3), 150, id="tangent_between_poles"),
    pytest.param((2, 5, 4), 276, id="tangent_across_poles"),
    pytest.param((2, 5, 5), 538, id="secant"),
    pytest.param((2, 5, 6), 101, id="inverse_sine"),
    pytest.param((2, 5, 7), 827, id="inverse_tangent"),
    pytest.param((2, 6, 1), 151, id="hyperbolic_sine"),
    pytest.param((2, 6, 2), 151, id="hyperbolic_cosine"),
    pytest.param((2, 6, 3), 668, id="hyperbolic_tangent"),
    pytest.param((2, 6, 4), 342, id="hyperbolic_cotangent"),
    pytest.param((2, 6, 5), 375, id="hyperbolic_secant"),
    pytest.param((2, 6, 6), 275, id="hyperbolic_cosecant"),
    pytest.param((2, 6, 7), 161, id="inverse_hyperbolic_sine"),
    pytest.param((2, 6, 8), 150, id="inverse_hyperbolic_cosine"),
    pytest.param((2, 6, 9), 141, id="inverse_hyperbolic_tangent"),
    pytest.param((2, 7, 1, 1), 199, id="normalized_sinc_function"),
    pytest.param((2, 7, 1, 2), 434, id="dirichlet_kernel"),
    pytest.param((2, 7, 1, 3), 406, id="fejer_kernel"),
    pytest.param((2, 7, 1, 4), 518, id="lanczos_kernel"),
    pytest.param((2, 7, 2, 1), 306, id="gamma_function"),
    pytest.param((2, 7, 2, 2), 252, id="stirlings_approximation"),
    pytest.param((2, 7, 2, 3), 381, id="digamma_function"),
    pytest.param((2, 7, 2, 4), 442, id="log_gamma_function"),
    pytest.param((2, 7, 2, 5), 383, id="barnes_g_function"),
    pytest.param((2, 7, 2, 6), 489, id="reciprocal_gamma_function"),
    pytest.param((2, 7, 2, 7), 341, id="hadamards_gamma_function"),
    pytest.param((2, 7, 2, 8), 540, id="polygamma_function"),
    pytest.param((2, 7, 3, 1), 262, id="exponential_integral_ei"),
    pytest.param((2, 7, 3, 2), 251, id="logarithmic_integral_li"),
    pytest.param((2, 7, 3, 3), 304, id="sine_integral_si"),
    pytest.param((2, 7, 3, 4), 210, id="cosine_integral_ci"),
    pytest.param((2, 7, 3, 5), 379, id="exponential_integral_e_n"),
    pytest.param((2, 7, 4, 1), 318, id="fresnel_integral_c"),
    pytest.param((2, 7, 4, 2), 258, id="fresnel_integral_s"),
    pytest.param((2, 7, 4, 3), 270, id="imaginary_error_function"),
    pytest.param((2, 7, 4, 4), 182, id="dawson_function"),
    pytest.param((2, 7, 4, 5), 315, id="error_function"),
    pytest.param((2, 7, 5, 1), 341, id="airy_function_ai"),
    pytest.param((2, 7, 5, 2), 294, id="airy_function_bi"),
    pytest.param((2, 7, 5, 3), 452, id="derivative_of_the_airy_function_ai"),
    pytest.param((2, 7, 5, 4), 377, id="derivative_of_the_airy_function_bi"),
    pytest.param((2, 7, 5, 5), 384, id="scorer_function_gi"),
    pytest.param((2, 7, 5, 6), 265, id="scorer_function_hi"),
    pytest.param((2, 7, 6, 1), 404, id="bessel_function_of_the_1st_kind"),
    pytest.param((2, 7, 6, 2), 340, id="bessel_function_of_the_2nd_kind"),
    pytest.param((2, 7, 6, 3), 400, id="modified_bessel_function_of_the_1st_kind"),
    pytest.param((2, 7, 6, 4), 493, id="modified_bessel_function_of_the_2nd_kind"),
    pytest.param((2, 7, 7, 1), 464, id="parabolic_cylinder_function_d"),
    pytest.param((2, 7, 7, 2), 376, id="parabolic_cylinder_function_v"),
    pytest.param((2, 7, 8, 1), 482, id="kummer_function_m"),
    pytest.param((2, 7, 8, 2), 373, id="tricomi_function_u"),
    pytest.param((2, 7, 8, 3), 274, id="whittaker_function_m"),
    pytest.param((2, 7, 8, 4), 296, id="whittaker_function_w"),
    pytest.param((2, 7, 9, 1), 512, id="incomplete_elliptic_integral_of_the_1st_kind"),
    pytest.param((2, 7, 9, 2), 427, id="incomplete_elliptic_integral_of_the_2nd_kind"),
    pytest.param((2, 7, 9, 3), 428, id="complete_elliptic_integral_of_the_1st_kind"),
    pytest.param((2, 7, 9, 4), 174, id="complete_elliptic_integral_of_the_2nd_kind"),
    pytest.param((2, 7, 9, 5), 423, id="incomplete_elliptic_integral_of_the_3rd_kind"),
    pytest.param((2, 7, 9, 6), 292, id="complete_elliptic_integral_of_the_3rd_kind"),
    pytest.param((2, 7, 10, 1), 350, id="jacobi_theta_function_1"),
    pytest.param((2, 7, 10, 2), 453, id="jacobi_theta_function_3"),
    pytest.param((2, 7, 11, 1), 340, id="jacobi_elliptic_function_sn"),
    pytest.param((2, 7, 11, 2), 360, id="jacobi_elliptic_function_cn"),
    pytest.param((2, 7, 11, 3), 453, id="jacobi_elliptic_function_dn"),
    pytest.param((2, 7, 12, 1), 467, id="weierstrass_elliptic_function"),
    pytest.param((2, 7, 12, 2), 306, id="weierstrass_zeta_function"),
    pytest.param((2, 7, 12, 3), 387, id="weierstrass_sigma_function"),
    pytest.param((2, 7, 13, 1), 428, id="riemann_zeta_function"),
    pytest.param((2, 7, 13, 2), 370, id="polylogarithm"),
    pytest.param((2, 7, 13, 3), 340, id="clausen_function"),
    pytest.param((2, 7, 13, 4), 439, id="hurwitz_zeta_function"),
    pytest.param((2, 7, 13, 5), 413, id="dirichlet_eta_function"),
    pytest.param((2, 7, 13, 6), 363, id="hardy_z_function"),
    pytest.param((2, 8, 1, 1), 348, id="normal_density"),
    pytest.param((2, 8, 1, 2), 288, id="student_s_t_density"),
    pytest.param((2, 8, 1, 3), 291, id="cauchy_density"),
    pytest.param((2, 8, 1, 4), 288, id="logistic_density"),
    pytest.param((2, 8, 1, 5), 383, id="laplace_density"),
    pytest.param((2, 8, 1, 6), 418, id="gumbel_density"),
    pytest.param((2, 8, 1, 7), 364, id="generalized_normal_density"),
    pytest.param((2, 8, 1, 8), 462, id="skew_normal_density"),
    pytest.param((2, 8, 1, 9), 533, id="exponentially_modified_gaussian_density"),
    pytest.param((2, 8, 1, 10), 372, id="generalized_extreme_value_density"),
    pytest.param((2, 8, 2, 1), 308, id="gamma_density"),
    pytest.param((2, 8, 2, 2), 278, id="chi_squared_density"),
    pytest.param((2, 8, 2, 3), 312, id="log_normal_density"),
    pytest.param((2, 8, 2, 4), 336, id="weibull_density"),
    pytest.param((2, 8, 2, 5), 327, id="f_density"),
    pytest.param((2, 8, 2, 6), 373, id="inverse_gaussian_density"),
    pytest.param((2, 8, 2, 7), 406, id="inverse_gamma_density"),
    pytest.param((2, 8, 2, 8), 326, id="log_logistic_density"),
    pytest.param((2, 8, 2, 9), 328, id="chi_density"),
    pytest.param((2, 8, 2, 10), 447, id="burr_xii_density"),
    pytest.param((2, 8, 3, 1), 538, id="beta_density"),
    pytest.param((2, 8, 3, 2), 466, id="von_mises_density"),
    pytest.param((2, 8, 3, 3), 306, id="logit_normal_density"),
    pytest.param((2, 8, 3, 4), 239, id="irwin_hall_density"),
    pytest.param((2, 8, 3, 5), 344, id="wrapped_cauchy_density"),
    pytest.param((2, 9, 1, 1), 280, id="normal_cdf"),
    pytest.param((2, 9, 1, 2), 366, id="student_s_t_cdf"),
    pytest.param((2, 9, 1, 3), 280, id="cauchy_cdf"),
    pytest.param((2, 9, 1, 4), 280, id="logistic_cdf"),
    pytest.param((2, 9, 1, 5), 280, id="laplace_cdf"),
    pytest.param((2, 9, 1, 6), 635, id="gumbel_cdf"),
    pytest.param((2, 9, 1, 7), 521, id="generalized_normal_cdf"),
    pytest.param((2, 9, 1, 8), 703, id="skew_normal_cdf"),
    pytest.param((2, 9, 1, 9), 828, id="exponentially_modified_gaussian_cdf"),
    pytest.param((2, 9, 1, 10), 442, id="generalized_extreme_value_cdf"),
    pytest.param((2, 9, 2, 1), 371, id="gamma_cdf"),
    pytest.param((2, 9, 2, 2), 349, id="chi_squared_cdf"),
    pytest.param((2, 9, 2, 3), 304, id="log_normal_cdf"),
    pytest.param((2, 9, 2, 4), 315, id="weibull_cdf"),
    pytest.param((2, 9, 2, 5), 408, id="f_cdf"),
    pytest.param((2, 9, 2, 6), 311, id="inverse_gaussian_cdf"),
    pytest.param((2, 9, 2, 7), 356, id="inverse_gamma_cdf"),
    pytest.param((2, 9, 2, 8), 352, id="log_logistic_cdf"),
    pytest.param((2, 9, 2, 9), 351, id="chi_cdf"),
    pytest.param((2, 9, 2, 10), 408, id="burr_xii_cdf"),
    pytest.param((2, 9, 3, 1), 362, id="beta_cdf"),
    pytest.param((2, 9, 3, 2), 436, id="von_mises_cdf"),
    pytest.param((2, 9, 3, 3), 306, id="logit_normal_cdf"),
    pytest.param((2, 9, 3, 4), 314, id="irwin_hall_cdf"),
    pytest.param((2, 9, 3, 5), 435, id="wrapped_cauchy_cdf"),
    pytest.param((2, 10, 1), 405, id="tukey_lambda_quantile_function"),
    pytest.param((2, 10, 2), 368, id="probit_function"),
    pytest.param((2, 10, 3), 338, id="gumbel_quantile_function"),
    pytest.param((2, 10, 4), 215, id="logit_function"),
    pytest.param((2, 10, 5), 335, id="generalized_extreme_value_quantile_function"),
    pytest.param((2, 11, 1), 569, id="gaussian_error_linear_unit"),
    pytest.param((2, 11, 2), 495, id="swish"),
    pytest.param((2, 11, 3), 470, id="softplus"),
    pytest.param((2, 11, 4), 688, id="exponential_linear_unit"),
    pytest.param((2, 11, 5), 570, id="mish"),
    pytest.param((2, 11, 6), 239, id="softsign"),
    pytest.param((2, 11, 7), 201, id="leaky_relu"),
    pytest.param((2, 11, 8), 330, id="logistic_sigmoid"),
    pytest.param((2, 11, 9), 233, id="relu"),
    pytest.param((2, 12, 1), 151, id="heaviside_step"),
    pytest.param((2, 12, 2), 186, id="floor_function"),
    pytest.param((2, 12, 3), 176, id="sawtooth_wave"),
    pytest.param((2, 12, 4), 156, id="pulse_wave"),
    pytest.param((2, 12, 5), 230, id="triangle_wave"),
    pytest.param((2, 12, 6), 519, id="rectified_sine_wave"),
    pytest.param((2, 12, 7), 231, id="fourier_partial_sum_of_the_square_wave"),
    pytest.param((2, 12, 8), 446, id="fourier_partial_sum_of_the_sawtooth_wave"),
    pytest.param((2, 12, 9), 389, id="butterworth_filter_gain"),
    pytest.param((2, 12, 10), 437, id="chebyshev_filter_gain"),
    pytest.param((2, 12, 11), 1046, id="smoothstep"),
    pytest.param((2, 13, 1), 400, id="tukey_window"),
    pytest.param((2, 13, 2), 182, id="daubechies_d4_scaling_function"),
    pytest.param((2, 13, 3), 129, id="daubechies_d4_wavelet"),
    pytest.param((2, 13, 4), 293, id="damped_oscillation"),
    pytest.param((2, 13, 5), 441, id="ricker_wavelet"),
    pytest.param((2, 13, 6), 361, id="morlet_wavelet"),
    pytest.param((2, 13, 7), 488, id="cosine_sum_window"),
    pytest.param((2, 13, 8), 371, id="kaiser_window"),
    pytest.param((2, 14, 1), 400, id="diode_in_series_with_a_resistor"),
    pytest.param((2, 14, 2), 398, id="annuity_value_against_the_interest_rate"),
    pytest.param((2, 14, 3), 383, id="black_scholes_price_against_the_volatility"),
    pytest.param((2, 14, 4), 394, id="reduced_van_der_waals_isotherm"),
    pytest.param((2, 14, 5), 447, id="lennard_jones_and_mie_potentials"),
    pytest.param((2, 14, 6), 345, id="keplers_equation"),
    pytest.param((2, 14, 7), 325, id="colebrook_equation"),
    pytest.param((2, 14, 8), 349, id="tan_x_equals_x_without_its_poles"),
    pytest.param((2, 14, 9), 301, id="plancks_law"),
    pytest.param((2, 14, 10), 400, id="morse_potential"),
    pytest.param((2, 14, 11), 328, id="rachford_rice_equation"),
    pytest.param((2, 15, 1), 540, id="ackley_function"),
    pytest.param((2, 15, 2), 407, id="schwefel_function"),
    pytest.param((2, 15, 3), 393, id="griewank_function"),
    pytest.param((2, 15, 4), 276, id="gramacy_lee_function"),
    pytest.param((2, 15, 5), 382, id="rastrigin_function"),
    pytest.param((2, 15, 6), 266, id="forrester_function"),
    pytest.param((2, 15, 7), 310, id="levy_function"),
    pytest.param((2, 15, 8), 284, id="shubert_function"),
    pytest.param((2, 15, 9), 466, id="michalewicz_function"),
    pytest.param((2, 15, 10), 431, id="styblinski_tang_function"),
    pytest.param((2, 16, 1), 439, id="weierstrass_function"),
    pytest.param((2, 16, 2), 156, id="riemann_non_differentiable_function"),
    pytest.param((2, 16, 3), 927, id="takagi_landsberg_function"),
    pytest.param((2, 16, 4), 824, id="cantor_function"),
    pytest.param((2, 16, 5), 308, id="minkowski_question_mark_function"),
    pytest.param((2, 16, 6), 992, id="salem_singular_function"),
    pytest.param((2, 16, 7), 911, id="chirp"),
    pytest.param((2, 16, 8), 171, id="log_periodic_oscillation"),
    pytest.param((2, 16, 9), 107, id="pompeiu_function"),
    pytest.param((2, 16, 10), 1271, id="non_analytic_smooth_function"),
    pytest.param((2, 16, 11), 213, id="volterra_function"),
]


def test_the_parametrization_names_every_formula_of_category_2():
    """`CANDIDATE_COUNTS` names exactly the formulas of category 2."""
    # --- act --------------------------
    formula_numbers_in_category = {formula.number for formula in FormulaRegistry.formulas() if formula.number[0] == 2}

    # --- assert -----------------------
    assert {param.values[0] for param in CANDIDATE_COUNTS} == formula_numbers_in_category


@pytest.mark.parametrize("formula_number, n_candidates", CANDIDATE_COUNTS)
def test_every_formula_gives_its_number_of_candidates_with_opposite_signs_at_the_bounds(formula_number, n_candidates):
    """A formula gives about its expected number of candidates, and at ``c = 0`` each candidate is negative at one bound
    of its interval and positive at the other."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act --------------------------
    candidates = formula.build_all_candidates()

    # --- assert -----------------------
    assert len(candidates) == pytest.approx(n_candidates, abs=_COUNT_TOLERANCE)
    for candidate in candidates:
        value_at_a, value_at_b = (_value_or_infinity(candidate, x) for x in (candidate.a, candidate.b))
        assert min(value_at_a, value_at_b) < 0.0 < max(value_at_a, value_at_b), candidate.id


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _value_or_infinity(candidate: CandidateTestProblem, x: float) -> float:
    """Return the candidate's value at `x` and ``c = 0``, or infinity where it overflows.

    On overflow, a numba-compiled formula returns infinity, while plain Python raises. The infinity returned here is
    positive, because every formula of the category that overflows does so at a positive value.
    """
    try:
        return candidate.xc_fun(x, 0.0)
    except OverflowError:
        return math.inf
