"""This module holds the exponential integrals ``Ei`` and ``E1``, and the difference of 2 values of ``Ei``.

``Ei(x)`` is minus the principal value of the integral of ``exp(-t)/t`` over ``t`` from ``-x`` to infinity (DLMF
6.2.5). On the real line, ``Ei``:

- has a logarithmic singularity at 0;
- has its only zero at 0.3725;
- grows as ``exp(x)/x`` for a large ``x``;
- approaches 0 from below as ``-exp(x)/|x|`` toward minus infinity.

``E1(z)`` is the integral of ``exp(-t)/t`` over ``t`` from ``z`` to infinity, for ``z > 0`` (DLMF 6.2.1).

`exponential_integral_ei` is within 4 ulps, also next to its zero. It computes ``Ei(x)`` in 1 of these ways,
depending on the range of ``x``:

- **below 0:** ``-E1(-x)`` (DLMF 6.2.6). `exponential_integral_e1` takes ``E1(z)`` from Boost.Math's rational
  approximations for ``z`` below 0.5 and above 1, and from a Taylor series in between, where Boost's approximation for
  ``z`` below 1 cancels;
- **above 0 and below 3:** Boost.Math's form ``(x - x0)*R(x) + ln(x/x0)``, with ``x0`` the zero and ``R`` a rational
  function, so that ``Ei`` keeps its relative accuracy next to the zero;
- **from 3 to 6:** a Taylor series about 3.75 or 5.25, where Boost's rational function loses accuracy;
- **above 6:** Boost.Math's form ``F(x)*exp(x)/x + x``, with ``F`` a rational function.

`exponential_integral_ei_difference` computes ``Ei(r + offset) - Ei(r)`` without cancellation next to ``offset = 0``:

- where ``|offset|`` is below ``|r|/8`` and at most 1, it integrates the derivative ``exp(t)/t`` from ``r`` to ``r +
  offset`` as a power series in ``offset``;
- elsewhere, the 2 values of ``Ei`` differ by enough that their difference does not cancel.

Sources: Boost.Math's ``expint.hpp``, its rational approximations for 53 bits; the formulas of the NIST Digital Library
of Mathematical Functions (DLMF, https://dlmf.nist.gov/6).
"""

# The rational approximations of this module are ported from C++ code under the Boost Software License 1.0,
# (C) Copyright John Maddock 2007 and Matt Borland 2024; THIRD_PARTY_NOTICES.md holds that code's copyright and
# license notice.

import math

import numba

from .exponential_integral_taylor_coefficients import (
    E1_TAYLOR_COEFFICIENTS_AT_0_625,
    E1_TAYLOR_COEFFICIENTS_AT_0_875,
    EI_TAYLOR_COEFFICIENTS_AT_3_75,
    EI_TAYLOR_COEFFICIENTS_AT_5_25,
)
from .polynomials import evaluate_polynomial_in_ascending_powers

# The zero of Ei is `_EI_ZERO_HI` + `_EI_ZERO_LO`, as Boost splits it: `_EI_ZERO_HI` has its last 3 bits 0, so that
# x - _EI_ZERO_HI is exact next to the zero; `_EI_ZERO_HI` is also the zero rounded to float64.
_EI_ZERO_HI = 1677624236387711.0 / 4503599627370496.0
_EI_ZERO_LO = 0.131401834143860282009280387409357165515556574352422001206362e-16
# `_EXP_40` is exp(40), the factor that `_ei_above_6` splits off from exp(x) above 41.
_EXP_40 = 2.35385266837019985407899910749034804508871617254555467236651e17
# Above `_EXP_X_MINUS_40_OVERFLOW_X`, exp(x - 40) overflows float64; above `_E1_UNDERFLOW_Z`, E1(z) underflows to 0.
_EXP_X_MINUS_40_OVERFLOW_X = 749.782712893384
_E1_UNDERFLOW_Z = 746.0

# `exponential_integral_ei_difference` sums the power series where |offset| < |r|*`_SERIES_MAX_RELATIVE_OFFSET` and
# |offset| <= 1; the series then converges at least as fast as a geometric series with ratio 1/8.
_SERIES_MAX_RELATIVE_OFFSET = 0.125

# fmt: off
# The tuples below hold the coefficients of Boost.Math's rational approximations of E1 and Ei for 53 bits, from the
# constant term up, as Boost lists them.
_E1_BELOW_1_Y = 0.66373538970947265625
_E1_BELOW_1_P = (
    0.0865197248079397976498, 0.0320913665303559189999, -0.245088216639761496153, -0.0368031736257943745142,
    -0.00399167106081113256961, -0.000111507792921197858394,
)
_E1_BELOW_1_Q = (
    1.0, 0.37091387659397013215, 0.056770677104207528384, 0.00427347600017103698101, 0.000131049900798434683324,
    -0.528611029520217142048e-6,
)
_E1_ABOVE_1_P = (
    -0.121013190657725568138e-18, -0.999999999999998811143, -43.3058660811817946037, -724.581482791462469795,
    -6046.8250112711035463, -27182.6254466733970467, -66598.2652345418633509, -86273.1567711649528784,
    -54844.4587226402067411, -14751.4895786128450662, -1185.45720315201027667,
)
_E1_ABOVE_1_Q = (
    1.0, 45.3058660811801465927, 809.193214954550328455, 7417.37624454689546708, 38129.5594484818471461,
    113057.05869159631492, 192104.047790227984431, 180329.498380501819718, 86722.3403467334749201,
    18455.4124737722049515, 1229.20784182403048905, -0.776491285282330997549,
)
_EI_UP_TO_6_P = (
    2.98677224343598593013, 0.356343618769377415068, 0.780836076283730801839, 0.114670926327032002811,
    0.0499434773576515260534, 0.00726224593341228159561, 0.00115478237227804306827, 0.000116419523609765200999,
    0.798296365679269702435e-5, 0.2777056254402008721e-6,
)
_EI_UP_TO_6_Q = (
    1.0, -1.17090412365413911947, 0.62215109846016746276, -0.195114782069495403315, 0.0391523431392967238166,
    -0.00504800158663705747345, 0.000389034007436065401822, -0.138972589601781706598e-4,
)
_EI_6_TO_10_Y = 1.158985137939453125
_EI_6_TO_10_P = (
    0.00139324086199402804173, -0.0349921221823888744966, -0.0264095520754134848538, -0.00761224003005476438412,
    -0.00247496209592143627977, -0.000374885917942100256775, -0.554086272024881826253e-4,
    -0.396487648924804510056e-5,
)
_EI_6_TO_10_Q = (
    1.0, 0.744625566823272107711, 0.329061095011767059236, 0.100128624977313872323, 0.0223851099128506347278,
    0.00365334190742316650106, 0.000402453408512476836472, 0.263649630720255691787e-4,
)
_EI_10_TO_20_Y = 1.0869731903076171875
_EI_10_TO_20_P = (
    -0.00893891094356945667451, -0.0484607730127134045806, -0.0652810444222236895772, -0.0478447572647309671455,
    -0.0226059218923777094596, -0.00720603636917482065907, -0.00155941947035972031334,
    -0.000209750022660200888349, -0.138652200349182596186e-4,
)
_EI_10_TO_20_Q = (
    1.0, 1.97017214039061194971, 1.86232465043073157508, 1.09601437090337519977, 0.438873285773088870812,
    0.122537731979686102756, 0.0233458478275769288159, 0.00278170769163303669021, 0.000159150281166108755531,
)
_EI_20_TO_40_Y = 1.03937530517578125
_EI_20_TO_40_P = (
    -0.00356165148914447597995, -0.0229930320357982333406, -0.0449814350482277917716, -0.0453759383048193402336,
    -0.0272050837209380717069, -0.00994403059883350813295, -0.00207592267812291726961,
    -0.000192178045857733706044, -0.113161784705911400295e-9,
)
_EI_20_TO_40_Q = (
    1.0, 2.84354408840148561131, 3.6599610090072393012, 2.75088464344293083595, 1.2985244073998398643,
    0.383213198510794507409, 0.0651165455496281337831, 0.00488071077519227853585,
)
_EI_ABOVE_40_Y = 1.013065338134765625
_EI_ABOVE_40_P = (
    -0.0130653381347656243849, 0.19029710559486576682, 94.7365094537197236011, -2516.35323679844256203,
    18932.0850014925993025, -38703.1431362056714134,
)
_EI_ABOVE_40_Q = (
    1.0, 61.9733592849439884145, -2354.56211323420194283, 22329.1459489893079041, -70126.245140396567133,
    54738.2833147775537106, 8297.16296356518409347,
)
# fmt: on


@numba.njit
def exponential_integral_ei(x: float) -> float:
    """Return the exponential integral ``Ei(x)``, within 4 ulps: minus infinity at 0, NaN for NaN.

    The result is infinite above about 716, where ``Ei(x)`` overflows float64, and 0 below about -746, where it
    underflows.
    """
    if math.isnan(x):
        return x
    elif x < 0.0:
        return -exponential_integral_e1(-x)
    elif x == 0.0:
        return -math.inf
    elif x < 3.0:
        return _ei_up_to_6(x)
    elif x <= 4.5:
        return evaluate_polynomial_in_ascending_powers(x - 3.75, EI_TAYLOR_COEFFICIENTS_AT_3_75)
    elif x <= 6.0:
        return evaluate_polynomial_in_ascending_powers(x - 5.25, EI_TAYLOR_COEFFICIENTS_AT_5_25)
    else:
        return _ei_above_6(x)


@numba.njit
def exponential_integral_ei_difference(offset: float, r: float) -> float:
    """Return ``Ei(r + offset) - Ei(r)`` with full precision, also next to ``offset = 0``.

    The difference keeps its relative accuracy, about 1e-15, on both sides of the singularity at 0, also where
    ``Ei(r)`` is close to its limit 0 toward minus infinity:

    - where ``|offset|`` is below ``|r|/8`` and at most 1, the function integrates the derivative ``exp(t)/t`` from
      ``r`` to ``r + offset`` as a power series in ``offset``;
    - elsewhere, it is the difference of the 2 values of ``Ei``.

    The result is infinite where ``r`` or ``r + offset`` is the singularity 0, and NaN where ``r`` or ``offset`` is NaN.
    """
    if abs(offset) < _SERIES_MAX_RELATIVE_OFFSET * abs(r) and abs(offset) <= 1.0:
        return _ei_difference_by_series(offset, r)
    else:
        return exponential_integral_ei(r + offset) - exponential_integral_ei(r)


@numba.njit
def exponential_integral_e1(z: float) -> float:
    """Return ``E1(z)`` for ``z > 0``, within 3 ulps, and 0 above 746, where ``E1(z)`` underflows float64.

    Above 700, the factor ``exp(-z)`` is applied in 2 halves, so that a value in the subnormal range keeps its bits.
    """
    if z < 0.5:
        rational = evaluate_polynomial_in_ascending_powers(z, _E1_BELOW_1_P) / evaluate_polynomial_in_ascending_powers(
            z, _E1_BELOW_1_Q
        )
        return rational + z - math.log(z) - _E1_BELOW_1_Y
    elif z <= 0.75:
        return evaluate_polynomial_in_ascending_powers(z - 0.625, E1_TAYLOR_COEFFICIENTS_AT_0_625)
    elif z <= 1.0:
        return evaluate_polynomial_in_ascending_powers(z - 0.875, E1_TAYLOR_COEFFICIENTS_AT_0_875)
    elif z > _E1_UNDERFLOW_Z:
        return 0.0
    else:
        inverse = 1.0 / z
        factor = 1.0 + evaluate_polynomial_in_ascending_powers(
            inverse, _E1_ABOVE_1_P
        ) / evaluate_polynomial_in_ascending_powers(inverse, _E1_ABOVE_1_Q)
        if z > 700.0:
            exp_minus_half_z = math.exp(-0.5 * z)
            return (factor / z * exp_minus_half_z) * exp_minus_half_z
        else:
            return factor * (math.exp(-z) / z)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _ei_up_to_6(x: float) -> float:
    """Return ``Ei(x)`` for ``0 < x <= 6`` as Boost.Math's ``(x - x0)*R(x) + ln(x/x0)``, with ``x0`` the zero of ``Ei``.

    ``x - x0`` is ``(x - _EI_ZERO_HI) - _EI_ZERO_LO``, whose first subtraction is exact next to the zero; within 0.1 of
    the zero, ``ln(x/x0)`` is ``log1p((x - x0)/x0)``, which keeps its relative accuracy there. Boost.Math uses this form
    up to 6, but from 3 on it loses accuracy, so `exponential_integral_ei` calls `_ei_up_to_6` only below 3.
    """
    offset = (x - _EI_ZERO_HI) - _EI_ZERO_LO
    t = x / 3.0 - 1.0
    result = offset * (
        evaluate_polynomial_in_ascending_powers(t, _EI_UP_TO_6_P)
        / evaluate_polynomial_in_ascending_powers(t, _EI_UP_TO_6_Q)
    )
    if abs(offset) < 0.1:
        return result + math.log1p(offset / _EI_ZERO_HI)
    else:
        return result + math.log(x / _EI_ZERO_HI)


@numba.njit
def _ei_above_6(x: float) -> float:
    """Return ``Ei(x)`` for ``x > 6`` as Boost.Math's ``F(x)*exp(x)/x + x``, with ``F`` a rational function.

    Above 41, ``exp(x)`` is ``exp(x - 40)*exp(40)``, so that the result is finite as long as ``Ei(x)`` is.
    """
    if x <= 10.0:
        t = x / 2.0 - 4.0
        factor = _EI_6_TO_10_Y + evaluate_polynomial_in_ascending_powers(
            t, _EI_6_TO_10_P
        ) / evaluate_polynomial_in_ascending_powers(t, _EI_6_TO_10_Q)
    elif x <= 20.0:
        t = x / 5.0 - 3.0
        factor = _EI_10_TO_20_Y + evaluate_polynomial_in_ascending_powers(
            t, _EI_10_TO_20_P
        ) / evaluate_polynomial_in_ascending_powers(t, _EI_10_TO_20_Q)
    elif x <= 40.0:
        t = x / 10.0 - 3.0
        factor = _EI_20_TO_40_Y + evaluate_polynomial_in_ascending_powers(
            t, _EI_20_TO_40_P
        ) / evaluate_polynomial_in_ascending_powers(t, _EI_20_TO_40_Q)
    else:
        t = 1.0 / x
        factor = _EI_ABOVE_40_Y + evaluate_polynomial_in_ascending_powers(
            t, _EI_ABOVE_40_P
        ) / evaluate_polynomial_in_ascending_powers(t, _EI_ABOVE_40_Q)
    if x < 41.0:
        return factor * (math.exp(x) / x) + x
    elif x > _EXP_X_MINUS_40_OVERFLOW_X:
        return math.inf
    else:
        return factor * (math.exp(x - 40.0) / x) * _EXP_40 + x


@numba.njit
def _ei_difference_by_series(offset: float, r: float) -> float:
    """Return ``Ei(r + offset) - Ei(r)`` for ``|offset| < |r|/8`` and ``|offset| <= 1``, by a power series.

    ``Ei(r + offset) - Ei(r)`` is the integral of ``exp(t)/t`` over ``t`` from ``r`` to ``r + offset``, which is
    ``exp(r)/r*sum over k of c_k*offset^(k + 1)/(k + 1)``, with ``c_k = sum over j <= k of (-1/r)^(k - j)/j!``, the
    coefficients of the power series in ``s = t - r`` of ``exp(s)/(1 + s/r)``.

    The series stops once a bound on its next term, ``|offset|*b_k``, with ``b_k = sum over j <= k of
    |offset|^j/j!*|offset/r|^(k - j)``, falls below 2^-60 of the sum; the sum is at least 0.3 times ``|offset|``, so the
    loop ends at the latest once ``b_k`` falls below 0.3 times 2^-60.

    ``exp(r)`` is applied in 2 halves, so that the result is finite where ``Ei`` is, up to about 716.
    """
    minus_inverse_r = -1.0 / r
    ratio = abs(offset / r)
    coefficient = 1.0
    reciprocal_factorial = 1.0
    abs_offset_to_k = 1.0
    bound = 1.0
    power = offset
    total = offset
    k = 0
    while bound * abs(offset) > 2.0**-60 * abs(total):
        k += 1
        reciprocal_factorial /= k
        abs_offset_to_k *= abs(offset)
        coefficient = coefficient * minus_inverse_r + reciprocal_factorial
        bound = bound * ratio + abs_offset_to_k * reciprocal_factorial
        power *= offset
        total += coefficient * power / (k + 1)
    exp_half_r = math.exp(0.5 * r)
    return exp_half_r / r * total * exp_half_r
