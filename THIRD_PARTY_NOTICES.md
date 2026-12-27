# Third-party notices

sunnbear is licensed under the Apache License 2.0 (see `LICENSE`). Parts of it derive from the third-party code below, which keeps its own license.

## ModAB-Root-Finding

- **Used in:** the package `src/sunnbear/_core/solvers/bracketing/modab/`. Its classes `ModAB` and `ModABSafeguarded` are ported from this C# code.
- **Source:** https://github.com/Proektsoft-EOOD/ModAB-Root-Finding, at commit `0d6efd59e5dcb34b7bccf90e1d4a9eee6d486e70`:
  - `ModAB` from `MDPI-Algorithms-Data/CSharp code/Numerical/Solvers/ModAB.cs`, the code of Table A1 of Ganchovski et al. (2026), https://doi.org/10.3390/a19050332;
  - `ModABSafeguarded` from `MDPI-Algorithms-Data-2/Root/Solvers/SgModAB.cs`, with the secant `SafeSecant` of `MDPI-Algorithms-Data-2/Root/Node.cs`.
- **License:** MIT, with the same license text in the folders `MDPI-Algorithms-Data` and `MDPI-Algorithms-Data-2`:

```text
MIT License

Copyright (c) 2026 Ned Ganchovski

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## xsf

- **Used in:** the package `src/sunnbear/_core/utils/math_functions/`, whose functions below are ported from this C++ code:
  - `special_functions/bessel.py`: the Bessel functions `bessel_j0`, `bessel_j1`, `bessel_y0`, `bessel_y1` and `bessel_i0_scaled`;
  - `elementary_functions/elementary_functions.py`: `log1p_minus_argument`;
  - `special_functions/incomplete_gamma.py`, with the table of `special_functions/incomplete_gamma_asymptotic_coefficients.py`: `regularized_incomplete_gamma` and `regularized_incomplete_gamma_complement`;
  - `special_functions/incomplete_beta.py`: `regularized_incomplete_beta`, `regularized_incomplete_beta_complement` and `log_beta`;
  - `special_functions/zeta.py`: in `riemann_zeta`, its function `_zeta_minus_one_by_cephes_approximation_and_sums` and its Euler-Maclaurin sum `_zeta_minus_one_by_euler_maclaurin`;
  - `special_functions/fresnel_integrals.py`: the rational approximations of `fresnel_integral_c` and `fresnel_integral_s`;
  - `special_functions/sine_and_cosine_integrals.py`: the rational approximations of `sine_integral_minus_half_pi` and `cosine_integral`;
  - `distributions/normal_distribution.py`: `normal_quantile`.
- **Source:** https://github.com/scipy/xsf, its folder `include/xsf/cephes/`:
  - at commit `473a8f81df855a1426d5148448babcbcb7696403`: the functions `j0`, `y0`, `j1` and `y1` of `j0.h` and `j1.h`, with `polevl` and `p1evl` of `polevl.h`;
  - at commit `022708892681a253b8d80c5f6eb457425a7eee0e`:
    - the functions `igam` and `igamc` of `igam.h`, with the table of `igam_asymp_coeff.h`;
    - `log1pmx` and `lgam1p` of `unity.h`, and `ratevl` of `polevl.h`;
    - the function `incbet` of `incbet.h`, with `beta` and `lbeta` of `beta.h`;
    - the function `i0e` of `i0.h`, with `chbevl` of `chbevl.h`;
    - the function `zetac_positive` of `zetac.h`, its branches above 10, and the function `zeta` of `zeta.h`, the Hurwitz zeta function, at its argument `q = 2`;
    - the function `fresnl` of `fresnl.h`;
    - the function `sici` of `sici.h`;
    - the function `ndtri` of `ndtri.h`.

  SciPy's developers translated these files into C++ from the Cephes Math Library, apart from SciPy's own additions:
  - the asymptotic series of `igam.h` with its table, and its series of `igamc` for small arguments;
  - `log1pmx` and `lgam1p` of `unity.h`;
  - `ratevl` of `polevl.h`.

  The translated files keep their Cephes header, such as "Cephes Math Library Release 2.8: June, 2000. Copyright 1984, 1987, 1989, 2000 by Stephen L. Moshier" in `j0.h`.
- **License:** BSD 3-Clause:

```text
BSD 3-Clause License

Copyright (c) 2024, SciPy

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its
   contributors may be used to endorse or promote products derived from
   this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## Boost.Math

- **Used in:** the package `src/sunnbear/_core/utils/math_functions/`:
  - `special_functions/incomplete_gamma.py`: the coefficients of its Lanczos approximation of the gamma function;
  - `distributions/owens_t_function.py`: the function `owens_t`, ported from SciPy's translation of Boost.Math's code for Owen's T function;
  - `special_functions/zeta.py`: in `riemann_zeta`, its rational approximations in `_zeta_by_boost_approximations`, and the arrangement of the reflection formula in `_zeta_by_reflection`;
  - `special_functions/exponential_integral.py`: the rational approximations of `exponential_integral_ei` and `exponential_integral_e1`;
  - `special_functions/exponential_integral_e_n.py`: the continued fraction in its function `_e_n_by_continued_fraction`, and the limit of `x` below which `exponential_integral_e_n` sums the power series;
  - the package `special_functions/bessel_real_order/`:
    - `hankel_expansion.py`: Hankel's expansion in its function `_hankel_series_rest`;
    - `miller_recurrence.py`: Miller's recurrence;
    - `second_kind.py`: Temme's series in its function `_bessel_yv_and_yv_of_next_order_by_temme_series`, and the continued fraction of Steed's method in its function `_steed_continued_fraction`;
  - the package `special_functions/modified_bessel_real_order/`:
    - `first_kind.py`: the continued fraction in its function `_ratio_of_bessel_iv_to_iv_of_next_order`;
    - `second_kind.py`: Temme's series in its function `_bessel_kv_and_kv_of_next_order_by_temme_series`, and the continued fraction of Steed's method in its function `_bessel_kv_scaled_and_kv_scaled_of_next_order_by_steed_method`;
  - `special_functions/gamma/gamma_and_digamma.py`: the correction of a rounded order in `reciprocal_gamma_of_sum`;
  - `special_functions/elliptic_integrals/first_and_second_kind.py`: Carlson's integrals in its functions `_carlson_rf` and `_carlson_rd`;
  - `special_functions/airy_functions/airy_large_arguments.py`: Steed's continued fraction in its function `_steed_continued_fraction_minus_1`.
- **Sources:**
  - https://github.com/scipy/xsf, at commit `022708892681a253b8d80c5f6eb457425a7eee0e`, its folder `include/xsf/cephes/`:
    - `lanczos.h`, which SciPy's developers formed from `lanczos.hpp` of Boost.Math, and which keeps that file's notice: "(C) Copyright John Maddock 2006.";
    - `owens_t.h`, SciPy's translation of Boost.Math's code for Owen's T function, which keeps that code's notice: "Copyright Benjamin Sobotta 2012".
  - https://github.com/boostorg/math, at commit `75dfb9eb3c0b6ef1f8cac00c5b8d55b4cd8362e8`, its folder `include/boost/math/special_functions/`:
    - `zeta.hpp`, its function `zeta_imp_prec` for 53 bits and its function `zeta_imp`, with the notice "Copyright John Maddock 2007, 2014.";
    - `expint.hpp`, its functions `expint_1_rational` and `expint_i_imp` for 53 bits, its function `expint_as_fraction`, and its function `expint_imp`, for the limit between the power series and the continued fraction, with the notices "Copyright John Maddock 2007." and "Copyright Matt Borland 2024.";
    - `detail/bessel_jy.hpp`, its functions `hankel_PQ`, `temme_jy` and `CF2_jy`, with the notice "Copyright (c) 2006 Xiaogang Zhang";
    - `struve.hpp`, its function `neumann_series`, for the start order, the scaling and the normalization of Miller's recurrence, and its function `scale`, for the correction of a rounded order, with the notice "(C) Copyright Nick Thompson 2026.";
    - `ellint_rf.hpp`, its function `ellint_rf_imp`, and `ellint_rd.hpp`, its function `ellint_rd_imp`, with the notices "Copyright (c) 2006 Xiaogang Zhang, 2015 John Maddock" and "Copyright (c) 2024 Matt Borland";
    - `detail/bessel_ik.hpp`, its functions `temme_ik`, `CF1_ik` and `CF2_ik`, with the notices "Copyright (c) 2006 Xiaogang Zhang" and "Copyright (c) 2024 Matt Borland".
- **License:** Boost Software License 1.0:

```text
Boost Software License - Version 1.0 - August 17th, 2003

Permission is hereby granted, free of charge, to any person or organization
obtaining a copy of the software and accompanying documentation covered by
this license (the "Software") to use, reproduce, display, distribute,
execute, and transmit the Software, and to prepare derivative works of the
Software, and to permit third-parties to whom the Software is furnished to
do so, all subject to the following:

The copyright notices in the Software and this entire statement, including
the above license grant, this restriction and the following disclaimer,
must be included in all copies of the Software, in whole or in part, and
all derivative works of the Software, unless such copies or derivative
works are solely in the form of machine-executable object code generated by
a source language processor.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE, TITLE AND NON-INFRINGEMENT. IN NO EVENT
SHALL THE COPYRIGHT HOLDERS OR ANYONE DISTRIBUTING THE SOFTWARE BE LIABLE
FOR ANY DAMAGES OR OTHER LIABILITY, WHETHER IN CONTRACT, TORT OR OTHERWISE,
ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.
```

## mpmath

- **Used in:**
  - `src/sunnbear/_core/utils/math_functions/special_functions/hardy_z/riemann_siegel_formula.py`: the arrangement of the Riemann-Siegel formula in its functions `hardy_z_minus_level_by_riemann_siegel` and `_correction`;
  - `scripts/generate_riemann_siegel_coefficients.py`, a script that is not part of the installed package: the recurrence in its function `_compute_d`.
- **Source:** https://github.com/mpmath/mpmath, version 1.4.1, at commit `c1131e2d64abcbb57728ca8a499c920c0c69e67f`, its file `mpmath/functions/rszeta.py` by Juan Arias de Reyna: the functions `Rzeta_set` and `z_half`.
- **License:** BSD 3-Clause:

```text
Copyright (c) 2005-2026 Fredrik Johansson and mpmath contributors

All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

  a. Redistributions of source code must retain the above copyright notice,
     this list of conditions and the following disclaimer.
  b. Redistributions in binary form must reproduce the above copyright
     notice, this list of conditions and the following disclaimer in the
     documentation and/or other materials provided with the distribution.
  c. Neither the name of the copyright holder nor the names of its
     contributors may be used to endorse or promote products derived
     from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
ARE DISCLAIMED. IN NO EVENT SHALL THE REGENTS OR CONTRIBUTORS BE LIABLE FOR
ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY
OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH
DAMAGE.
```
