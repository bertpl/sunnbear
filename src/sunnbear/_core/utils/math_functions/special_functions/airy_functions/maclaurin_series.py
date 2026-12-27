"""This module sums the Maclaurin series of the Airy functions and the Scorer functions, in double-double arithmetic.

The terms cancel for ``x < 0``, and for ``Ai`` and ``Gi`` also for ``x > 0``. The cancellation grows with ``|x|``, and
leaves enough of the 32 digits of a double-double for a float64 result:

- for ``Ai``, from -14.5 to 8, because for ``x > 0`` the terms grow while ``Ai`` decays, so that more digits cancel;
- for the other functions, from -14.5 to 14.5.
"""

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
    DoubleDouble,
    dd_add,
    dd_div,
    dd_div_float,
    dd_mul,
    dd_mul_float,
    dd_sub,
    two_product,
)

# These are Ai(0), -Ai'(0) and sqrt(3) as double-doubles, computed with mpmath.
_AI_AT_0 = DoubleDouble(0.3550280538878172, 2.05233632436212e-17)
_MINUS_AI_DERIVATIVE_AT_0 = DoubleDouble(0.2588194037928068, -2.522243111610832e-17)
_SQRT_3 = DoubleDouble(1.7320508075688772, 1.0035084221806903e-16)
# The series stop once their terms are below this fraction of the largest term, which is less than the relative
# rounding error of a double-double.
_TOLERANCE = 1e-34


@numba.njit
def airy_functions_and_derivatives_by_maclaurin_series(
    x: float,
) -> tuple[DoubleDouble, DoubleDouble, DoubleDouble, DoubleDouble]:
    """Return ``Ai(x)``, ``Ai'(x)``, ``Bi(x)`` and ``Bi'(x)``, for ``|x|`` up to 14.5; ``Ai`` and ``Ai'`` only up to 8.

    With the 2 series ``f = 1 + x^3/(2*3) + x^6/(2*3*5*6) + ...`` and ``g = x + x^4/(3*4) + x^7/(3*4*6*7) + ...``,
    ``Ai = Ai(0)*f + Ai'(0)*g`` and ``Bi = sqrt(3)*(Ai(0)*f - Ai'(0)*g)`` (DLMF 9.4.1 and 9.4.3).
    """
    x_squared = two_product(x, x)
    x_cubed = dd_mul_float(x_squared, x)
    # g is summed as g/x, because the term of g' with x^k is the term of g/x with x^k, times k + 1
    f_term, g_term_over_x = DoubleDouble(1.0, 0.0), DoubleDouble(1.0, 0.0)
    f, g_over_x = f_term, g_term_over_x
    f_derivative, g_derivative = DoubleDouble(0.0, 0.0), g_term_over_x
    largest_term_size = 1.0
    term_size = 1.0
    k = 0
    while term_size > _TOLERANCE * largest_term_size:
        k += 3
        f_derivative = dd_add(f_derivative, dd_div_float(dd_mul(f_term, x_squared), k - 1.0))
        f_term = dd_div_float(dd_mul(f_term, x_cubed), (k - 1.0) * k)
        g_term_over_x = dd_div_float(dd_mul(g_term_over_x, x_cubed), k * (k + 1.0))
        f = dd_add(f, f_term)
        g_over_x = dd_add(g_over_x, g_term_over_x)
        g_derivative = dd_add(g_derivative, dd_mul_float(g_term_over_x, k + 1.0))
        # the factor k makes the stopping test cover the terms of the derivatives, which are larger
        term_size = k * (abs(f_term.hi) + abs(g_term_over_x.hi))
        largest_term_size = max(largest_term_size, term_size)
    # --- from f and g to Ai and Bi --------------
    p, q = dd_mul(_AI_AT_0, f), dd_mul(_MINUS_AI_DERIVATIVE_AT_0, dd_mul_float(g_over_x, x))
    p_derivative, q_derivative = dd_mul(_AI_AT_0, f_derivative), dd_mul(_MINUS_AI_DERIVATIVE_AT_0, g_derivative)
    return (
        dd_sub(p, q),
        dd_sub(p_derivative, q_derivative),
        dd_mul(_SQRT_3, dd_add(p, q)),
        dd_mul(_SQRT_3, dd_add(p_derivative, q_derivative)),
    )


@numba.njit
def scorer_functions_and_derivatives_by_maclaurin_series(x: float) -> tuple[float, float, float, float]:
    """Return ``Gi(x)``, ``Gi'(x)``, ``Hi(x)`` and ``Hi'(x)``, for ``|x|`` up to 14.5.

    ``Gi - Bi/3`` and ``Hi - 2/3*Bi`` are 0 at 0, and so are their derivatives (DLMF 9.12.6 and 9.12.7). ``Gi`` and
    ``Hi`` follow from the solution ``W`` of ``W'' = x*W + 1`` with ``W(0) = W'(0) = 0``: ``Gi = Bi/3 - W/pi`` and
    ``Hi = 2/3*Bi + W/pi``. The series of ``W`` is ``x^2/2 + x^5/(2*4*5) + x^8/(2*4*5*7*8) + ...``.
    """
    # --- W and W' -------------------------------
    x_squared = two_product(x, x)
    x_cubed = dd_mul_float(x_squared, x)
    w_term, w_derivative_term = dd_mul_float(x_squared, 0.5), DoubleDouble(x, 0.0)
    w, w_derivative = w_term, w_derivative_term
    largest_term_size = abs(w_derivative_term.hi)
    term_size = largest_term_size
    k = 0
    while term_size > _TOLERANCE * largest_term_size:
        k += 3
        w_term = dd_div_float(dd_mul(w_term, x_cubed), (k + 1.0) * (k + 2.0))
        w_derivative_term = dd_div_float(dd_mul(w_derivative_term, x_cubed), (k - 1.0) * (k + 1.0))
        w = dd_add(w, w_term)
        w_derivative = dd_add(w_derivative, w_derivative_term)
        term_size = abs(w_term.hi) + abs(w_derivative_term.hi)
        largest_term_size = max(largest_term_size, term_size)
    # --- from Bi and W to Gi and Hi -------------
    _, _, bi, bi_derivative = airy_functions_and_derivatives_by_maclaurin_series(x)
    third_of_bi, third_of_bi_derivative = dd_div_float(bi, 3.0), dd_div_float(bi_derivative, 3.0)
    w_over_pi, w_derivative_over_pi = dd_div(w, DD_PI), dd_div(w_derivative, DD_PI)
    return (
        dd_sub(third_of_bi, w_over_pi).hi,
        dd_sub(third_of_bi_derivative, w_derivative_over_pi).hi,
        dd_add(dd_mul_float(third_of_bi, 2.0), w_over_pi).hi,
        dd_add(dd_mul_float(third_of_bi_derivative, 2.0), w_derivative_over_pi).hi,
    )
