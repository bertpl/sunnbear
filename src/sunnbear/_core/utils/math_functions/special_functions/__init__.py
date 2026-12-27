"""This package holds special functions, 1 module per kind of function.

- `airy_functions`: the Airy functions ``Ai`` and ``Bi``, their derivatives, and the Scorer functions ``Gi`` and ``Hi``;
  also the difference of 2 values of each, the zeros of ``Ai`` and ``Bi``, the extrema of ``Gi``, and ``Ai`` and ``Bi``
  at ``r + offset`` without rounding the sum to a float64;
- `bessel`: the Bessel functions of orders 0 and 1;
- `bessel_real_order`: the Bessel functions of the 1st and 2nd kind of real order; for the 1st kind, also its value at
  ``r + offset`` without rounding the sum to a float64, and the difference of 2 of its values; for the 2nd kind, also
  its zeros;
- `clausen_function`: the Clausen function of real order;
- `confluent_hypergeometric`: functions of a double-double that return a double-double, with the prefix ``dd_``:
  Kummer's function ``M``, Tricomi's function ``U``, and the Whittaker functions of the 1st and 2nd kind;
- `daubechies_d4`: the Daubechies D4 scaling function and the Daubechies D4 wavelet;
- `dirichlet_and_fejer_kernels`: the Dirichlet kernel ``sin(n*x/2)/(n*sin(x/2))`` of an odd ``n``, and the square of
  that quotient, the Fejér kernel, for every ``n``, each minus a level;
- `dirichlet_eta`: the difference of 2 values of the Dirichlet eta function;
- `elliptic_integrals`: the difference of 2 values of each incomplete and complete elliptic integral of the 1st, 2nd and
  3rd kind;
- `erf_erfi_and_dawson`: the Dawson function ``D`` and the imaginary error function ``erfi``, and the difference of 2
  values of ``D``, of ``erfi`` and of the error function ``erf``;
- `euler_polynomial`: the Euler polynomial, divided by the height of its waves;
- `exponential_integral`: the exponential integrals ``Ei`` and ``E1``, and the difference of 2 values of ``Ei``;
- `exponential_integral_e_n`: the exponential integral ``E_n`` of an integer order ``n``, and the difference of 2 of its
  values;
- `fresnel_integrals`: the Fresnel integrals ``C`` and ``S``, and the difference of 2 values of each;
- `gamma`:

  - functions of float64 values: the gamma function, the difference of 2 of its values, 1/Gamma at a rounded sum, and
    an approximation of the digamma function;
  - functions of a double-double that return a double-double, with the prefix ``dd_``: ``Gamma``, ``ln|Gamma|``,
    ``1/Gamma``, the digamma function and its derivatives, the Barnes G function and Hadamard's gamma function;
  - the Bernoulli numbers;
- `hardy_z`: the Hardy Z function, minus a level;
- `hurwitz_zeta`: the difference of 2 values of the Hurwitz zeta function;
- `incomplete_beta`: ``log B(a, b)`` and the regularized incomplete beta function;
- `incomplete_gamma`: the regularized incomplete gamma function;
- `jacobi_elliptic_functions`: the Jacobi elliptic functions ``sn`` and ``cn``, their quarter period, and the difference
  of 2 values of ``dn``;
- `lambert_w`: the 2 real branches of the Lambert W function, minus a level;
- `lanczos_kernel`: the Lanczos kernel ``sinc(x)*sinc(x/n)``;
- `modified_bessel_real_order`: the modified Bessel functions of the 1st and 2nd kind of real order, and the difference
  of 2 values of each;
- `parabolic_cylinder_functions`: the parabolic cylinder functions ``D`` and ``V``, as functions of a double-double that
  return a double-double, with the prefix ``dd_``;
- `polylogarithm`: the polylogarithm of real order, for ``x <= 1``;
- `sinc`: the normalized sinc function, and the difference of 2 of its values;
- `sine_and_cosine_integrals`: the sine integral minus its limit pi/2, and the cosine integral;
- `theta_functions`: the 1st Jacobi theta function, and the difference of 2 values of the 3rd;
- `weierstrass_elliptic_functions`: the Weierstrass functions ``zeta`` and ``sigma``, and the difference of 2 values of
  the Weierstrass elliptic function ``p``;
- `zeta`: the Riemann zeta function, and the difference of 2 of its values.

These modules serve the modules above, and `nearest_multiple` also serves formulas:

- `nearest_multiple`: the index n of the multiple n*spacing nearest to x, and the offset x - n*spacing;
- `polynomials`: the evaluation of a polynomial;
- `reciprocal_power_difference`: the difference of 2 powers of a base, for the sums of the zeta functions;
- `exponential_integral_taylor_coefficients`: tables of Taylor coefficients of ``Ei`` and ``E1``;
- `sine_and_cosine_integral_taylor_segments`: the Taylor series of the sine and cosine integrals next to their zeros and
  where the terms of other formulas cancel.
"""

from .airy_functions import (
    airy_ai_and_derivative,
    airy_ai_derivative_difference,
    airy_ai_difference,
    airy_ai_of_sum,
    airy_ai_zero,
    airy_bi_and_derivative,
    airy_bi_derivative_difference,
    airy_bi_difference,
    airy_bi_of_sum,
    airy_bi_zero,
    scorer_gi_and_derivative,
    scorer_gi_difference,
    scorer_gi_extremum_left_of_maximum,
    scorer_hi_and_derivative,
    scorer_hi_difference,
)
from .bessel import bessel_i0_scaled, bessel_j0, bessel_j1, bessel_y0, bessel_y1
from .bessel_real_order import bessel_jv, bessel_jv_difference, bessel_jv_of_sum, bessel_yv, bessel_yv_zero
from .clausen_function import clausen_function
from .confluent_hypergeometric import dd_kummer_m, dd_tricomi_u, dd_whittaker_m, dd_whittaker_w
from .daubechies_d4 import daubechies_d4_scaling_function, daubechies_d4_wavelet
from .dirichlet_and_fejer_kernels import dirichlet_kernel_minus_level, fejer_kernel_minus_level
from .dirichlet_eta import dirichlet_eta_difference
from .elliptic_integrals import (
    complete_elliptic_integral_first_kind_difference,
    complete_elliptic_integral_second_kind_difference,
    complete_elliptic_integral_third_kind_difference,
    incomplete_elliptic_integral_first_kind_difference,
    incomplete_elliptic_integral_second_kind_difference,
    incomplete_elliptic_integral_third_kind_difference,
)
from .erf_erfi_and_dawson import (
    dawson_function,
    dawson_function_difference,
    erf_difference,
    erfi,
    erfi_difference,
)
from .euler_polynomial import scaled_euler_polynomial
from .exponential_integral import exponential_integral_ei, exponential_integral_ei_difference
from .exponential_integral_e_n import exponential_integral_e_n, exponential_integral_e_n_difference
from .fresnel_integrals import (
    fresnel_integral_c,
    fresnel_integral_c_difference,
    fresnel_integral_s,
    fresnel_integral_s_difference,
)
from .gamma import (
    HIGHEST_POLYGAMMA_ORDER,
    dd_barnes_g_function,
    dd_digamma,
    dd_hadamards_gamma_function,
    dd_log_abs_gamma,
    dd_polygamma,
    dd_reciprocal_gamma,
    gamma_function,
    gamma_function_difference,
)
from .hardy_z import hardy_z_minus_level
from .hurwitz_zeta import hurwitz_zeta_difference
from .incomplete_beta import log_beta, regularized_incomplete_beta, regularized_incomplete_beta_complement
from .incomplete_gamma import regularized_incomplete_gamma, regularized_incomplete_gamma_complement
from .jacobi_elliptic_functions import jacobi_cn, jacobi_dn_difference, jacobi_quarter_period, jacobi_sn
from .lambert_w import LOWEST_X_OF_LAMBERT_W, lambert_w_minus_level
from .lanczos_kernel import dd_lanczos_kernel
from .modified_bessel_real_order import bessel_iv, bessel_iv_difference, bessel_kv, bessel_kv_difference
from .nearest_multiple import nearest_multiple_index_and_offset
from .parabolic_cylinder_functions import dd_parabolic_cylinder_d, dd_parabolic_cylinder_v
from .polylogarithm import polylogarithm
from .sinc import sinc, sinc_difference
from .sine_and_cosine_integrals import cosine_integral, sine_integral_minus_half_pi
from .theta_functions import jacobi_theta_1, jacobi_theta_3_difference
from .weierstrass_elliptic_functions import weierstrass_p_difference, weierstrass_sigma, weierstrass_zeta
from .zeta import riemann_zeta, riemann_zeta_difference

__all__ = [
    "HIGHEST_POLYGAMMA_ORDER",
    "LOWEST_X_OF_LAMBERT_W",
    "airy_ai_and_derivative",
    "airy_ai_derivative_difference",
    "airy_ai_difference",
    "airy_ai_of_sum",
    "airy_ai_zero",
    "airy_bi_and_derivative",
    "airy_bi_derivative_difference",
    "airy_bi_difference",
    "airy_bi_of_sum",
    "airy_bi_zero",
    "bessel_i0_scaled",
    "bessel_iv",
    "bessel_iv_difference",
    "bessel_j0",
    "bessel_j1",
    "bessel_jv",
    "bessel_jv_difference",
    "bessel_jv_of_sum",
    "bessel_kv",
    "bessel_kv_difference",
    "bessel_y0",
    "bessel_y1",
    "bessel_yv",
    "bessel_yv_zero",
    "clausen_function",
    "complete_elliptic_integral_first_kind_difference",
    "complete_elliptic_integral_second_kind_difference",
    "complete_elliptic_integral_third_kind_difference",
    "cosine_integral",
    "daubechies_d4_scaling_function",
    "daubechies_d4_wavelet",
    "dawson_function",
    "dawson_function_difference",
    "dd_barnes_g_function",
    "dd_digamma",
    "dd_hadamards_gamma_function",
    "dd_kummer_m",
    "dd_lanczos_kernel",
    "dd_log_abs_gamma",
    "dd_parabolic_cylinder_d",
    "dd_parabolic_cylinder_v",
    "dd_polygamma",
    "dd_reciprocal_gamma",
    "dd_tricomi_u",
    "dd_whittaker_m",
    "dd_whittaker_w",
    "dirichlet_eta_difference",
    "dirichlet_kernel_minus_level",
    "erf_difference",
    "erfi",
    "erfi_difference",
    "exponential_integral_e_n",
    "exponential_integral_e_n_difference",
    "exponential_integral_ei",
    "exponential_integral_ei_difference",
    "fejer_kernel_minus_level",
    "fresnel_integral_c",
    "fresnel_integral_c_difference",
    "fresnel_integral_s",
    "fresnel_integral_s_difference",
    "gamma_function",
    "gamma_function_difference",
    "hardy_z_minus_level",
    "hurwitz_zeta_difference",
    "incomplete_elliptic_integral_first_kind_difference",
    "incomplete_elliptic_integral_second_kind_difference",
    "incomplete_elliptic_integral_third_kind_difference",
    "jacobi_cn",
    "jacobi_dn_difference",
    "jacobi_quarter_period",
    "jacobi_sn",
    "jacobi_theta_1",
    "jacobi_theta_3_difference",
    "lambert_w_minus_level",
    "log_beta",
    "nearest_multiple_index_and_offset",
    "polylogarithm",
    "regularized_incomplete_beta",
    "regularized_incomplete_beta_complement",
    "regularized_incomplete_gamma",
    "regularized_incomplete_gamma_complement",
    "riemann_zeta",
    "riemann_zeta_difference",
    "scaled_euler_polynomial",
    "scorer_gi_and_derivative",
    "scorer_gi_difference",
    "scorer_gi_extremum_left_of_maximum",
    "scorer_hi_and_derivative",
    "scorer_hi_difference",
    "sinc",
    "sinc_difference",
    "sine_integral_minus_half_pi",
    "weierstrass_p_difference",
    "weierstrass_sigma",
    "weierstrass_zeta",
]
