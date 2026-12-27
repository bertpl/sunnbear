"""Compute the coefficients of the Riemann-Siegel formula's correction terms, and write them into sunnbear's module.

`riemann_siegel_coefficients`, a module of `sunnbear._core.utils.math_functions.special_functions.hardy_z`, holds the
coefficients as float64 constants, so that sunnbear needs no mpmath at run time. The maintainer runs this script by hand
if the coefficients are to change, such as for another precision.

The formula is that of J. Arias de Reyna, "High precision computation of Riemann's zeta function by the Riemann-Siegel
formula, I", Math. Comp. 80 (2011), 995-1009, doi:10.1090/S0025-5718-2010-02426-3.

At the point ``1/2 + i*t`` of the critical line, its correction is a series in ``1/a``, with ``a = sqrt(t/(2*pi))``. The
coefficient of ``a^-k`` is a function of ``p = 1 - 2*(a - N)``, which lies in ``[-1, 1]``, with ``N`` the integer part
of ``a``::

    C_k(p) = pi^(-2*k) * sum over j from 0 to 3*k/2 of (pi/(2*i))^j * d(k, j) * F^(3*k - 2*j)(p)

    F(p) = (exp(i*pi*(p^2/2 + 3/8)) - i*sqrt(2)*cos(pi*p/2)) / (2*cos(pi*p))

``F^(m)`` is the ``m``-th derivative of ``F``, and the numbers ``d(k, j)`` come from a recurrence. The script computes
each ``C_k`` as a power series in ``p``.

Usage:

    uv run python scripts/generate_riemann_siegel_coefficients.py
"""

# `_compute_d` arranges the recurrence as mpmath's function `Rzeta_set` does. That function is in
# `mpmath/functions/rszeta.py`, which is Python code under the BSD 3-Clause license, (c) 2005-2026 Fredrik Johansson and
# mpmath contributors. THIRD_PARTY_NOTICES.md holds its copyright and license notice.

import itertools
import math
from pathlib import Path

import mpmath

_COEFFICIENTS_MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "src/sunnbear/_core/utils/math_functions/special_functions/hardy_z/riemann_siegel_coefficients.py"
)

# The quotient of 2 power series that gives F, and the derivatives of F, lose more than 100 digits to cancellation. With
# 150 digits, every coefficient is still correct to more digits than a float64 holds.
N_DIGITS = 150

# This is `LOWEST_T_OF_RIEMANN_SIEGEL_FORMULA` of the package's module `riemann_siegel_formula`; a smaller t would need
# more coefficients.
_LOWEST_T = 50.0
# The last coefficients of each C_k are left out as long as together they add less than this to the correction, at any p
# in [-1, 1] and any t from `_LOWEST_T` on. The table ends before the first C_k whose coefficients are all left out.
_TOLERANCE = 1e-19
# These 2 limits lie beyond the last coefficient that the tolerance keeps: the series of F in p^2 has `_N_TERMS_OF_F`
# terms, and k stays below `_N_ROWS_COMPUTED`.
_N_TERMS_OF_F = 80
_N_ROWS_COMPUTED = 30


def main() -> None:
    """Compute the coefficients, and replace the table in the module by them."""
    rows = compute_correction_coefficients(N_DIGITS)
    before, _, rest = _COEFFICIENTS_MODULE_PATH.read_text().partition("# fmt: off\n")
    _, _, after = rest.partition("# fmt: on\n")
    _COEFFICIENTS_MODULE_PATH.write_text(f"{before}# fmt: off\n{_build_table_source(rows)}# fmt: on\n{after}")
    n_coefficients = sum(len(row) for row in rows)
    print(f"wrote {n_coefficients} complex coefficients in {len(rows)} rows to {_COEFFICIENTS_MODULE_PATH}")


def compute_correction_coefficients(n_digits: int) -> list[list[complex]]:
    """Return the coefficients of ``C_k(p)``, 1 row for each ``k`` from 0 up, computed with `n_digits` digits.

    ``C_k`` is even in ``p`` for an even ``k``, and odd for an odd ``k``, so row ``k`` holds the coefficients of
    ``p^(k % 2)``, ``p^(k % 2 + 2)``, ``p^(k % 2 + 4)``, ... `_TOLERANCE` sets where each row ends, and the last row.
    """
    with mpmath.workdps(n_digits):
        series_of_f = _compute_series_of_f()
        d = _compute_d()
        lowest_a = mpmath.sqrt(_LOWEST_T / (2 * mpmath.pi))
        rows = []
        for k in range(_N_ROWS_COMPUTED):
            row = _compute_series_of_c(k, d, series_of_f)
            omitted = mpmath.mpf(0)
            while row and (omitted + abs(row[-1])) * lowest_a**-k < _TOLERANCE:
                omitted += abs(row.pop())
            if not row:
                break
            rows.append([complex(coefficient) for coefficient in row])
    return rows


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _compute_series_of_f() -> list[mpmath.mpc]:
    """Return the coefficients of ``p^0``, ``p^2``, ``p^4``, ... of ``F(p)``, as the quotient of 2 power series."""
    phase = mpmath.expjpi(mpmath.mpf(3) / 8)
    numerator, denominator = [], []
    for n in range(_N_TERMS_OF_F):
        exponential = phase * (mpmath.mpc(0, 1) * mpmath.pi / 2) ** n / mpmath.factorial(n)
        cosine = (-1) ** n * (mpmath.pi / 2) ** (2 * n) / mpmath.factorial(2 * n)
        numerator.append(exponential - mpmath.mpc(0, 1) * mpmath.sqrt(2) * cosine)
        denominator.append(2 * (-1) ** n * mpmath.pi ** (2 * n) / mpmath.factorial(2 * n))
    quotient = []
    for n in range(_N_TERMS_OF_F):
        rest = numerator[n] - mpmath.fsum(quotient[m] * denominator[n - m] for m in range(n))
        quotient.append(rest / denominator[0])
    return quotient


def _compute_d() -> dict[tuple[int, int], mpmath.mpf]:
    """Return the numbers ``d(k, j)`` of the critical line, for ``j`` from 0 to ``3*k/2``."""
    d = {(0, 0): mpmath.mpf(1)}
    for k in range(1, _N_ROWS_COMPUTED):
        for j in range(3 * k // 2 + 1):
            m = 3 * k - 2 * j
            if m > 0:
                d[k, j] = d.get((k - 1, j), 0) / (4 * m) - (m + 1) * d.get((k - 1, j - 2), 0)
            else:
                # the recurrence divides by m; at m = 0, d(k, j) follows from the condition that the sum over i from 0
                # to j of (-1)^(j - i)*(2*(j - i))!/(j - i)!*d(k, i) is 0
                d[k, j] = -mpmath.fsum(
                    (-1) ** (j - i) * d[k, i] * mpmath.factorial(2 * (j - i)) / mpmath.factorial(j - i)
                    for i in range(j)
                )
    return d


def _compute_series_of_c(
    k: int, d: dict[tuple[int, int], mpmath.mpf], series_of_f: list[mpmath.mpc]
) -> list[mpmath.mpc]:
    """Return the coefficients of ``p^(k % 2)``, ``p^(k % 2 + 2)``, ... of ``C_k(p)``."""
    # the highest derivative takes the most terms from the series of F
    n_coefficients = _N_TERMS_OF_F - math.ceil(3 * k / 2)
    row = [mpmath.mpc(0)] * n_coefficients
    for j in range(3 * k // 2 + 1):
        m = 3 * k - 2 * j
        factor = d[k, j] * (mpmath.pi / mpmath.mpc(0, 2)) ** j / mpmath.pi ** (2 * k)
        for i in range(n_coefficients):
            # the m-th derivative of p^n is n*(n - 1)*...*(n - m + 1)*p^(n - m)
            power = 2 * i + k % 2
            n = power + m
            row[i] += factor * series_of_f[n // 2] * mpmath.ff(n, m)
    return row


def _build_table_source(rows: list[list[complex]]) -> str:
    """Return the Python source of the table that holds `rows`, with 2 coefficients per line."""
    lines = ["RIEMANN_SIEGEL_COEFFICIENTS = ("]
    for row in rows:
        lines.append("    np.array([")
        lines += ["        " + ", ".join(map(repr, pair)) + "," for pair in itertools.batched(row, 2)]
        lines.append("    ]),")
    lines.append(")")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
