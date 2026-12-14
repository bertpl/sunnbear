"""This package holds special functions, 1 module per kind of function.

- `bessel`: the Bessel functions of orders 0 and 1;
- `gamma`: the gamma function, and the difference of 2 of its values;
- `incomplete_beta`: ``log B(a, b)`` and the regularized incomplete beta function;
- `incomplete_gamma`: the regularized incomplete gamma function;
- `sinc`: the normalized sinc function, and the difference of 2 of its values.
"""

from .bessel import bessel_i0_scaled, bessel_j0, bessel_j1, bessel_y0, bessel_y1
from .gamma import gamma_function, gamma_function_difference
from .incomplete_beta import log_beta, regularized_incomplete_beta, regularized_incomplete_beta_complement
from .incomplete_gamma import regularized_incomplete_gamma, regularized_incomplete_gamma_complement
from .sinc import sinc, sinc_difference

__all__ = [
    "bessel_i0_scaled",
    "bessel_j0",
    "bessel_j1",
    "bessel_y0",
    "bessel_y1",
    "gamma_function",
    "gamma_function_difference",
    "log_beta",
    "regularized_incomplete_beta",
    "regularized_incomplete_beta_complement",
    "regularized_incomplete_gamma",
    "regularized_incomplete_gamma_complement",
    "sinc",
    "sinc_difference",
]
