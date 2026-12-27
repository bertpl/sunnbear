"""This package holds the Hardy Z function on the real line, minus a level.

``Z(t) = exp(i*theta(t))*zeta(1/2 + i*t)``, with ``theta`` the Riemann-Siegel theta function. It is real and even, its
absolute value is ``|zeta(1/2 + i*t)|``, and its roots are the ``t`` of the zeros of the Riemann zeta function on the
critical line. The first one lies near 14.13.

`hardy_z_minus_level` computes ``Z`` in 1 of 2 ways, depending on ``|t|``:

- **below 50:** from ``zeta(1/2 + i*t)``, by an Euler-Maclaurin sum;
- **from 50 on:** by the Riemann-Siegel formula, a sum of ``sqrt(t/(2*pi))`` cosines and a correction.

The modules are:

- `hardy_z_minus_level`: the public function, which chooses the method;
- `euler_maclaurin_sum`: the method for ``|t|`` below 50;
- `riemann_siegel_formula`: the method for ``|t|`` from 50 on;
- `riemann_siegel_coefficients`: the table of coefficients of the correction in the Riemann-Siegel formula;
- `riemann_siegel_theta`: the function ``theta``, as a double-double;
- `cosine_and_sine`: the cosine and the sine of a double-double angle, as float64 values;
- `logarithms_of_integers`: ``ln(n)`` of an integer ``n``, as a double-double.

The angles of the sums are double-doubles, because they grow as ``t*ln(t)``: a float64 angle of 3e4 has a rounding error
of about 4e-12, which its cosine passes on to ``Z``.

Sources:

- the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov): 25.10 for ``Z``, ``theta`` and the
  Riemann-Siegel formula, and 25.2(iii) for the Euler-Maclaurin sum;
- J. Arias de Reyna, "High precision computation of Riemann's zeta function by the Riemann-Siegel formula, I", Math.
  Comp. 80 (2011), 995-1009, doi:10.1090/S0025-5718-2010-02426-3, for the correction to any order;
- mpmath's ``functions/rszeta.py``, by the author of that article, for the arrangement of the formula.
"""

from .hardy_z_minus_level import hardy_z_minus_level

__all__ = ["hardy_z_minus_level"]
