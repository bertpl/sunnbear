"""This package holds the functions of continuous probability distributions, 1 module per distribution.

Each distribution's module holds:

- its log-density, as ``<name>_log_density``;
- the difference of the log-density between 2 positions, as ``<name>_log_density_ratio``;
- the log-density's derivative, as ``<name>_log_density_derivative``.

Unless its docstring says otherwise, a module uses the textbook density at scale 1 without its normalizing constant, as
the formulas of the continuous probability densities do.

A log-density ratio keeps full precision where its 2 positions are nearly equal: it takes ``u``, the difference of the
2 positions, which the caller computes with full precision.

Some modules hold more of their distribution, such as its CDF. Three modules hold functions that distributions share:

- `owens_t_function` holds Owen's T function, which gives the CDF of the skew normal distribution;
- `weighted_mills_ratio` holds an integral over the upper tail of the normal density, which gives the CDF of the skew
  normal and of the exponentially modified Gaussian distribution where their closed forms cancel;
- `cdf_difference` builds a distribution's CDF difference from its functions, with full precision where its 2
  positions are nearly equal.
"""

from .beta_distribution import beta_log_density, beta_log_density_derivative, beta_log_density_ratio
from .cauchy_distribution import (
    cauchy_cdf_difference,
    cauchy_density_difference,
    cauchy_log_density,
    cauchy_log_density_derivative,
    cauchy_log_density_ratio,
    cauchy_log_normalized_density,
)
from .chi_distribution import chi_log_density, chi_log_density_derivative, chi_log_density_ratio
from .chi_squared_distribution import (
    chi_squared_log_density,
    chi_squared_log_density_derivative,
    chi_squared_log_density_ratio,
)
from .exponentially_modified_gaussian_distribution import (
    exponentially_modified_gaussian_cdf,
    exponentially_modified_gaussian_cdf_complement,
    exponentially_modified_gaussian_cdf_difference,
    exponentially_modified_gaussian_density,
    exponentially_modified_gaussian_log_density,
    exponentially_modified_gaussian_log_density_derivative,
    exponentially_modified_gaussian_log_density_ratio,
    exponentially_modified_gaussian_log_normalized_density,
)
from .f_distribution import (
    f_distribution_log_density,
    f_distribution_log_density_derivative,
    f_distribution_log_density_ratio,
)
from .gamma_distribution import gamma_log_density, gamma_log_density_derivative, gamma_log_density_ratio
from .generalized_normal_distribution import (
    generalized_normal_cdf_difference,
    generalized_normal_log_density,
    generalized_normal_log_density_derivative,
    generalized_normal_log_density_ratio,
    generalized_normal_log_normalized_density,
)
from .gumbel_distribution import (
    gumbel_cdf,
    gumbel_cdf_difference,
    gumbel_log_density,
    gumbel_log_density_derivative,
    gumbel_log_density_ratio,
)
from .inverse_gamma_distribution import (
    inverse_gamma_log_density,
    inverse_gamma_log_density_derivative,
    inverse_gamma_log_density_ratio,
)
from .inverse_gaussian_distribution import (
    inverse_gaussian_log_density,
    inverse_gaussian_log_density_derivative,
    inverse_gaussian_log_density_ratio,
)
from .irwin_hall_distribution import (
    irwin_hall_density,
    irwin_hall_density_difference,
    irwin_hall_log_density,
    irwin_hall_log_density_derivative,
    irwin_hall_log_density_ratio,
)
from .laplace_distribution import (
    laplace_cdf_difference,
    laplace_log_density,
    laplace_log_density_derivative,
    laplace_log_density_ratio,
    laplace_log_normalized_density,
)
from .log_logistic_distribution import (
    log_logistic_log_density,
    log_logistic_log_density_derivative,
    log_logistic_log_density_ratio,
)
from .log_normal_distribution import (
    log_normal_log_density,
    log_normal_log_density_derivative,
    log_normal_log_density_ratio,
)
from .logistic_distribution import (
    logistic,
    logistic_cdf_difference,
    logistic_log_density,
    logistic_log_density_derivative,
    logistic_log_density_ratio,
    softplus,
    softplus_difference,
)
from .logit_normal_distribution import (
    logit_normal_log_density,
    logit_normal_log_density_derivative,
    logit_normal_log_density_ratio,
)
from .normal_distribution import (
    normal_cdf,
    normal_cdf_complement,
    normal_cdf_difference,
    normal_density,
    normal_log_cdf,
    normal_log_cdf_derivative,
    normal_log_cdf_plus_half_square,
    normal_log_cdf_ratio,
    normal_log_density,
    normal_log_density_derivative,
    normal_log_density_ratio,
    normal_log_normalized_density,
    normal_mills_ratio,
)
from .owens_t_function import owens_t
from .skew_normal_distribution import (
    skew_normal_cdf,
    skew_normal_cdf_complement,
    skew_normal_cdf_difference,
    skew_normal_density,
    skew_normal_log_density,
    skew_normal_log_density_derivative,
    skew_normal_log_density_ratio,
    skew_normal_log_normalized_density,
)
from .students_t_distribution import (
    students_t_cdf,
    students_t_cdf_complement,
    students_t_cdf_difference,
    students_t_density,
    students_t_log_density,
    students_t_log_density_derivative,
    students_t_log_density_ratio,
    students_t_log_normalized_density,
)
from .von_mises_distribution import (
    von_mises_cdf,
    von_mises_cdf_complement,
    von_mises_log_density,
    von_mises_log_density_derivative,
    von_mises_log_density_ratio,
)
from .weibull_distribution import weibull_log_density, weibull_log_density_derivative, weibull_log_density_ratio
from .weighted_mills_ratio import weighted_mills_ratio
from .wrapped_cauchy_distribution import (
    wrapped_cauchy_density_difference,
    wrapped_cauchy_log_density,
    wrapped_cauchy_log_density_derivative,
    wrapped_cauchy_log_density_ratio,
)

__all__ = [
    "beta_log_density",
    "beta_log_density_derivative",
    "beta_log_density_ratio",
    "cauchy_cdf_difference",
    "cauchy_density_difference",
    "cauchy_log_density",
    "cauchy_log_density_derivative",
    "cauchy_log_density_ratio",
    "cauchy_log_normalized_density",
    "chi_log_density",
    "chi_log_density_derivative",
    "chi_log_density_ratio",
    "chi_squared_log_density",
    "chi_squared_log_density_derivative",
    "chi_squared_log_density_ratio",
    "exponentially_modified_gaussian_cdf",
    "exponentially_modified_gaussian_cdf_complement",
    "exponentially_modified_gaussian_cdf_difference",
    "exponentially_modified_gaussian_density",
    "exponentially_modified_gaussian_log_density",
    "exponentially_modified_gaussian_log_density_derivative",
    "exponentially_modified_gaussian_log_density_ratio",
    "exponentially_modified_gaussian_log_normalized_density",
    "f_distribution_log_density",
    "f_distribution_log_density_derivative",
    "f_distribution_log_density_ratio",
    "gamma_log_density",
    "gamma_log_density_derivative",
    "gamma_log_density_ratio",
    "generalized_normal_cdf_difference",
    "generalized_normal_log_density",
    "generalized_normal_log_density_derivative",
    "generalized_normal_log_density_ratio",
    "generalized_normal_log_normalized_density",
    "gumbel_cdf",
    "gumbel_cdf_difference",
    "gumbel_log_density",
    "gumbel_log_density_derivative",
    "gumbel_log_density_ratio",
    "inverse_gamma_log_density",
    "inverse_gamma_log_density_derivative",
    "inverse_gamma_log_density_ratio",
    "inverse_gaussian_log_density",
    "inverse_gaussian_log_density_derivative",
    "inverse_gaussian_log_density_ratio",
    "irwin_hall_density",
    "irwin_hall_density_difference",
    "irwin_hall_log_density",
    "irwin_hall_log_density_derivative",
    "irwin_hall_log_density_ratio",
    "laplace_cdf_difference",
    "laplace_log_density",
    "laplace_log_density_derivative",
    "laplace_log_density_ratio",
    "laplace_log_normalized_density",
    "log_logistic_log_density",
    "log_logistic_log_density_derivative",
    "log_logistic_log_density_ratio",
    "log_normal_log_density",
    "log_normal_log_density_derivative",
    "log_normal_log_density_ratio",
    "logistic",
    "logistic_cdf_difference",
    "logistic_log_density",
    "logistic_log_density_derivative",
    "logistic_log_density_ratio",
    "logit_normal_log_density",
    "logit_normal_log_density_derivative",
    "logit_normal_log_density_ratio",
    "normal_cdf",
    "normal_cdf_complement",
    "normal_cdf_difference",
    "normal_density",
    "normal_log_cdf",
    "normal_log_cdf_derivative",
    "normal_log_cdf_plus_half_square",
    "normal_log_cdf_ratio",
    "normal_log_density",
    "normal_log_density_derivative",
    "normal_log_density_ratio",
    "normal_log_normalized_density",
    "normal_mills_ratio",
    "owens_t",
    "skew_normal_cdf",
    "skew_normal_cdf_complement",
    "skew_normal_cdf_difference",
    "skew_normal_density",
    "skew_normal_log_density",
    "skew_normal_log_density_derivative",
    "skew_normal_log_density_ratio",
    "skew_normal_log_normalized_density",
    "softplus",
    "softplus_difference",
    "students_t_cdf",
    "students_t_cdf_complement",
    "students_t_cdf_difference",
    "students_t_density",
    "students_t_log_density",
    "students_t_log_density_derivative",
    "students_t_log_density_ratio",
    "students_t_log_normalized_density",
    "von_mises_cdf",
    "von_mises_cdf_complement",
    "von_mises_log_density",
    "von_mises_log_density_derivative",
    "von_mises_log_density_ratio",
    "weibull_log_density",
    "weibull_log_density_derivative",
    "weibull_log_density_ratio",
    "weighted_mills_ratio",
    "wrapped_cauchy_density_difference",
    "wrapped_cauchy_log_density",
    "wrapped_cauchy_log_density_derivative",
    "wrapped_cauchy_log_density_ratio",
]
