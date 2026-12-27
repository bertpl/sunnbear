"""Every formula of category 2 gives its expected number of candidates, each changing sign in its interval."""

import math

import pytest

from sunnbear._core.problems.core import CandidateTestProblem, FormulaRegistry

# Each entry holds a formula's number and its number of candidates.
#
# - A formula with a subset grid has the candidates of its sweeps and the valid tuples of its subset; a tuple that a
#   sweep holds too counts once:
#   - `Exponential` (2.4.1): 151 from the sweep of ``b`` at ``a = -b``, and 300 from the subset, 5 of them on the sweep;
#   - `LambertWEquation` (2.4.3): 279 and 81 from its 2 subsets, the tuples that put the root inside the interval; the
#     subsets share no tuple;
#   - `GompertzFunction` (2.4.4): the 300 tuples of its subset;
#   - `InverseTangent` (2.5.7): 241 from the sweep of ``b``, and 595 from the subset, 9 of them at ``d = 1``;
#   - `HyperbolicTangent` (2.6.3): 161 from the sweep of ``b``, and 514 from the subset, 4 of them at ``d = 1``;
#   - `TriangleWave` (2.12.5): 84 of the pairs with ``b`` below 2, and 157 from the subset, all with a wave below the
#     level at the upper bound; the 2 recipes share no tuple, because their ranges of ``b`` don't overlap;
#   - `SquareWaveFourierPartialSum` (2.12.7): 96 from the sweep of ``n``, and 137 from the subset, none at ``d = 0``;
#   - `ButterworthFilterGain` (2.12.9): 156 from the sweep of ``n``, and 247 from the subset, 2 of them at ``d = 1/2``;
#   - `ChebyshevFilterGain` (2.12.10): 176 from the sweep of ``n``, 255 from the subset, 2 of them at ``d = 1/2``, and
#     29 within the ripples;
#   - `Smoothstep` (2.12.11): 83 and 165 from the 2 sweeps of ``b``, and 800 from the subset, 2 of them on the sweep at
#     ``n = 1``;
#   - `WeierstrassFunction` (2.16.1): 26 from the sweep of ``n`` and 60 from the sweep of ``alpha``, which meet at 1
#     tuple, and 375 from the subset, 7 of them on the sweep of ``n`` and 15 on the sweep of ``alpha``, 1 of them on
#     both;
#   - `TakagiLandsbergFunction` (2.16.3): 34 from the sweep of ``d`` and 19 from the sweep of ``r``, which meet at 1
#     tuple, and 875 from the subset, none on either sweep;
#   - `CantorFunction` (2.16.4): 113 and 41 from the sweeps of ``d`` at ``y0`` = 0 and 1/4, and 500 and 192 from their
#     subsets, 20 and 3 of them on the sweep at the same ``y0``;
#   - `SalemSingularFunction` (2.16.6): 97 from the recipe at ``d = q``, and 500 and 400 from the subsets of small
#     levels and of levels across ``(0, 1)``; the subset of levels across ``(0, 1)`` shares 1 tuple with the recipe at
#     ``d = q`` and 4 with the subset of small levels;
#   - `Chirp` (2.16.7): 241 from the sweep of ``beta`` and 41 from the sweep of ``alpha``, which meet at 1 tuple, and
#     650 from the subset, 16 of them on the sweep of ``beta`` and 6 on the sweep of ``alpha``;
#   - `NonAnalyticSmoothFunction` (2.16.10): 111 from the wide sweep of ``p``, 46 from its finer sweep, 10 of them on
#     the wide sweep, 127 from the sweep of ``d``, and 1000 from the subset, 3 of them on the sweep of ``d``.
# - A simple polynomial (2.1.1) other than `Quintic` (2.1.1.6) combines every value of its first parameter, a power or a
#   term count, with every value of its second, a weight or a slope. The weights of `LinearPlusEvenPower` (2.1.1.1) and
#   `LinearPlusSumOfEvenPowers` (2.1.1.3) come in 2 sweeps, of 31 and 12 values. `LinearPlusEvenPower` adds 101 weights
#   at ``p = 2``, of which 3 are in the sweep of 12 already.
# - `Quintic` (2.1.1.6) has 1 candidate per tuple of its subset grid, so its count is the recipe's `n_tuples`.
# - A named polynomial (2.1.2) leaves out the parameter tuples with degree 1 that its recipes generate: 1 per formula,
#   except `GegenbauerPolynomial` (2.1.2.4) and `JacobiPolynomial` (2.1.2.5), whose subset grids hold 4 of them each,
#   and the formulas whose recipes generate no tuple with degree 1.
# - `AssociatedLegendrePolynomial` (2.1.2.11) and `EulerPolynomial` (2.1.2.13) keep the tuples whose function has
#   opposite signs at the 2 bounds. Each term of their sums below is the number of tuples that 1 recipe keeps, in the
#   order of the recipes.
# - `GeneralizedLaguerrePolynomial` (2.1.2.12) keeps every tuple of its 3 recipes, which share no tuple.
# - `SecularEquation` (2.2.1) keeps 126, 98 and 208 tuples of its 3 recipes, whose function has opposite signs at the 2
#   bounds.
# - `RationalChebyshevFunction` (2.2.2) keeps the 151 and 147 tuples whose interval holds every root.
# - `SerpentineCurve` (2.2.3) keeps every tuple of its 3 recipes: 180, 140 and 120.
# - `RungesFunction` (2.2.4) keeps every tuple of its 3 recipes, which share no tuple.
# - `Hyperbola` (2.2.5) keeps every tuple of its 4 recipes. The recipe whose function is very close to a line shares 1
#   tuple with the recipe whose function is extremely close to a line, at ``d = 2^25``, and 1 with the recipe of a
#   gentle curve, at ``d = 2^24``.
# - `NearEdgePower` (2.3.3) has 161 candidates whose interval starts at the edge of the power's domain, and 209 whose
#   interval starts near it: the pairs among its 41 powers and 9 distances that put a root inside the interval.
# - `NearPolePower` (2.3.4) keeps the 489 of the 540 tuples of its subset that put the root inside the interval.
# - `FarRootReciprocalPower` (2.3.6) keeps all 300 tuples of its subset.
# - `FarEdgePower` (2.3.7) has 101 tuples in which the square root is nearly a line, 71 in which it ranges from curved
#   to nearly a line, and a subset of 150 tuples of other powers. The 2 recipes of the square root share the tuple at
#   ``d = 10^7``, and the parameter conditions drop the 10 tuples at ``d = 1`` or ``p = 1``.
# - `Sine` (2.5.1) has 110 candidates from the sweep of a small ``b`` and 112 from the odd values of a large ``b``; both
#   recipes hold ``b = 1``, which counts once. `InverseSine` (2.5.6) has 1 at ``d = 0`` and 100 from the sweep of ``d``.
# - `LambertWFunction` (2.4.6), `Secant` (2.5.5) and `HyperbolicCosecant` (2.6.6) keep the tuples whose interval holds
#   the root. The recipes that lose tuples to this condition, each with the number of tuples that it keeps, are:
#   - of the Lambert W function, the recipe further along the main branch, 77 of 130, and the one further along the 2nd
#     branch, 119 of 120;
#   - of the secant, the recipe with the root on the side of half a valley, 67 of 110, and the one with poles and a
#     higher level, 73 of 130;
#   - of the hyperbolic cosecant, the recipe with the root next to the pole, 120 of 150, and the one with narrow
#     intervals, 27 of 40.
# - `HyperbolicCotangent` (2.6.4) keeps every tuple of its recipe where the function is nearly level. Of the 200 tuples
#   of its recipe next to the pole, it keeps the 158 with a root above the lower bound.
# - `NormalizedSincFunction` (2.7.1.1) has 12 candidates at its zeros, 120 from the level crossings on both sides of
#   the zeros, and 75 next to the maximum; 8 of the 120 lie at ``d = 0``, the same tuples as 8 of the zeros, so they
#   count once.
# - `DirichletKernel` (2.7.1.2) keeps the tuples whose kernel lies below the level at the upper bound, where the kernel
#   is ``1/n`` or ``-1/n``: 45 of 185 at its zeros, 129 of 130 on 1 peak, 179 of 181 across many peaks, and 86 of 150
#   among the small waves.
# - `FejerKernel` (2.7.1.3) keeps every tuple of 3 of its recipes: 80, 100 and 80. Of its recipe among the small waves,
#   it keeps the 141 of 160 whose kernel lies below the level at the upper bound; for an odd ``n``, the kernel is
#   ``1/n^2`` there.
# - `LanczosKernel` (2.7.1.4) keeps every tuple of 4 of its recipes: 38, 90, 90 and 160. Of its recipe among the small
#   waves, it keeps the 121 of 400 whose root lies inside the kernel and on a wave above 0.
# - `GammaFunction` (2.7.2.1) keeps the tuples of its 4 recipes whose ``|d|`` lies below the width, and whose interval
#   holds no pole: 106, 40, 100 and 60.
# - `DigammaFunction` (2.7.2.3) keeps the tuples whose function is negative at the lower bound and positive at the upper
#   bound: every tuple of its recipe at the positive root, 78 of the 80 between 2 poles, and 158 of the 160 across
#   poles.
# - `LogGammaFunction` (2.7.2.4) keeps the tuples whose ``|d|`` lies below the width, whose interval holds exactly ``m``
#   poles, and whose level lies above the function's value at the bound that is an extremum: 144 of 160, 40 of 44, 68 of
#   70, 41 of 45 and 152 of 170.
# - `BarnesGFunction` (2.7.2.5) keeps every tuple of its recipe with 1 root, and the 280 of the 650 with several roots
#   whose function has opposite signs at the 2 bounds, and whose values stay within the limit of 10^150.
# - `ReciprocalGammaFunction` (2.7.2.6) and `HadamardsGammaFunction` (2.7.2.7) keep the tuples whose function has
#   opposite signs at the 2 bounds.
# - `PolygammaFunction` (2.7.2.8) keeps the tuples whose interval holds the root and whose function has opposite signs
#   at the 2 bounds: 83 of 110 next to the pole at 0, all 80 on the tail, 106 of 130, 102 of 110 and 103 of 120 across
#   poles, and 61 of 70 between 2 poles.
# - `ExponentialIntegralEi` (2.7.3.1) keeps every tuple of its recipe at the zero, 24, and of its recipe right of the
#   singularity, 21. Of its other recipes, it keeps the tuples whose interval lies on 1 side of the singularity: 49 of
#   70 left of the singularity, 80 of 100 where Ei grows, and 72 of 85 on its tail.
# - `LogarithmicIntegralLi` (2.7.3.2) keeps the tuples whose interval holds the root: 132 of 190 next to the
#   singularity, and 118 of 170 further from it.
# - `SineIntegralSi` (2.7.3.3) keeps every tuple of its recipe below the limit, 170, and of its recipe at the limit, 60;
#   of its recipe above the limit, the 70 of 180 tuples whose last crest lies above the level.
# - `ExponentialIntegralEn` (2.7.3.5) keeps the 75 of 90 tuples of order 1 whose lower bound lies below the root, and
#   every tuple of its other recipes: 90, 100 and 120. The last 2 recipes share 2 tuples, at ``r = 8``.
# - `AiryFunctionAi` (2.7.5.1) and `AiryFunctionBi` (2.7.5.2) keep every tuple without a level. Of the tuples with a
#   level, they keep those whose root lies inside the interval; for Ai, the value at the lower bound must also lie above
#   the level:
#   - every tuple next to the last crest of Ai, 55;
#   - 99 of 100 on the tail of Ai;
#   - 78 of 80 across the waves of Ai;
#   - 96 of 180 on the growth of Bi, without waves below the level;
#   - 98 of 180 on the growth of Bi, with waves below the level.
# - `BesselFunctionOfTheFirstKind` (2.7.6.1) keeps every tuple of its subset at the zeros, 130; of its recipe at the
#   first zero, the 190 of 330 tuples whose lower bound lies above 0; and of its subset of level crossings, the 96 of
#   130 tuples whose interval holds the root and lies between the extrema next to the zero.
# - `ModifiedBesselFunctionOfTheSecondKind` (2.7.6.4) keeps the tuples with the root inside the interval, and with a
#   level that is not too low for a solver to square: 177 of 260 next to the pole at a low order, 124 of 230 next to it
#   at a high order, and 239 of 270 on the decay.
# - `CompleteEllipticIntegralOfTheFirstKind` (2.7.9.3) and `CompleteEllipticIntegralOfTheSecondKind` (2.7.9.4) keep the
#   tuples whose interval holds the root: the 1st keeps 155 of 190, 106 of 130 and 180 of 230, the 2nd 57 of 58 and
#   110 of 175.
#   So does `CompleteEllipticIntegralOfTheThirdKind` (2.7.9.6): it keeps 91 of 110, 109 of 130 and 100 of 130.
# - `JacobiThetaFunction3` (2.7.10.2) keeps the tuples whose function lies below the level at the upper bound, and falls
#   far enough below it between 2 peaks for a solver to square its values: 45 of 45, 87 of 110, 102 of 170, 82 of 90 and
#   128 of 180.
# - `JacobiEllipticFunctionDn` (2.7.11.3) keeps the tuples whose first root lies left of the lowest point, and whose
#   function lies below the level at the upper bound: 90 of 90, 158 of 170, 100 of 100 and 106 of 110.
# - `WeierstrassEllipticFunction` (2.7.12.1) keeps the tuples whose first root lies right of the lower bound, whose
#   function lies below the level at the upper bound, and falls far enough below it between 2 poles for a solver to
#   square its values: 63 of 80, 49 of 70, 132 of 300, 84 of 90 and 113 of 370.
# - `WeierstrassZetaFunction` (2.7.12.2) keeps the tuples whose function is positive at the lower bound and negative at
#   the upper bound: 91 of 100, 61 of 120 and 136 of 240.
# - `WeierstrassSigmaFunction` (2.7.12.3) keeps the tuples whose waves don't differ too much in height for a solver to
#   divide 2 function values: 40 of 40, 114 of 200, 85 of 130 and 90 of 170.
# - `RiemannZetaFunction` (2.7.13.1) keeps these tuples of its 5 recipes:
#   - with a root between 2 waves, the 108 of 126 whose function values stay within `HIGHEST_ABS_FUNCTION_VALUE`;
#   - across the waves, the 92 of 240 whose function has opposite signs at the 2 bounds (1 of these 92 tuples also
#     belongs to the recipe with a root between 2 waves);
#   - left of the pole, the 62 of 90 whose interval holds the root;
#   - right of the pole and next to it, the 70 of 100 whose interval holds the root;
#   - on the flat tail, every tuple, 100.
# - `HurwitzZetaFunction` (2.7.13.4) keeps the tuples whose interval holds the root and lies on 1 side of the pole,
#   whose function has opposite signs at the 2 bounds, and, right of the pole, whose function value at the upper bound
#   is neither too small nor too large to be squared:
#   - 57 of 80 next to the pole;
#   - 117 of 130 on the flat tail;
#   - 89 of 260 on the exponential growth right of the minimum;
#   - 72 of 270 next to the minimum;
#   - 86 of 210 left of the pole.
# - `DirichletEtaFunction` (2.7.13.5) and `HardyZFunction` (2.7.13.6) keep the tuples whose function has opposite signs
#   at the 2 bounds. `DirichletEtaFunction` also leaves out the tuples whose lower bound lies below -120 or is a root
#   of eta.
# - A density with whole-line support (2.8.1) has 2 subsets with the root left of the density's origin, and the skewed
#   ones 2 more with the root right of the origin. The subsets share no tuple, because each holds the distance toward
#   the origin either up to 1 or above it.
#
#   Each keeps only its valid tuples: those with a level p(r) of at least 2^-1000 and an interval that leaves out the
#   2nd root. Before the origin, nearly every tuple is valid; past it, the interval holds the 2nd root more often.
# - A density with half-line support (2.8.2) has 2 subsets, which share no tuple. With ``d1`` the distance from the root
#   to the lower bound, as a multiple of the root's distance to the support's end, 1 subset has the lower bound on the
#   support's end, at ``d1 = 1``, and the other has it inside the support, at ``d1 < 1``. Each keeps only its valid
#   tuples: those with a level p(r) of at least 2^-1000 and an interval that leaves out the 2nd root; with the bound on
#   the end, only those whose density also has no pole there.
# - A density with bounded support (2.8.3) and 2 support ends has subsets with the lower bound on the support's lower
#   end, d1 = 1, and inside it, d1 < 1; the beta density adds 3 named cases and the Irwin-Hall density 1 with the root
#   on an integer, where its polynomial pieces meet. A periodic formula has 2 subsets, with the interval before and past
#   the mode. Each keeps only its valid tuples.
# - A CDF with whole-line support (2.9.1) has 4 subsets, near-linear, body, tail and step, with the root left of the
#   origin, and a skewed one has 4 more with the root right of it. The subsets share no tuple, because the ranges of
#   ``r`` or of the distances of any 2 differ. Each keeps only its valid tuples, with a density of at least 2^-1000 at
#   the root; for the generalized normal and skew normal CDFs the left tail recipe, and for the exponentially modified
#   Gaussian CDF the right tail recipe, keeps only part of its tuples.
# - A CDF with half-line support (2.9.2) has 4 subsets: body, lower tail, upper tail and step, in that order. They share
#   no tuple. Each keeps only its valid tuples, with a density of at least 2^-1000 at the root, so several tail and step
#   recipes keep only part of their tuples.
# - A CDF with bounded support (2.9.3) and 2 support ends has 3 subsets: body, tail and step. A formula on the circle
#   has 4 subsets: near-linear, body, tail and step. The subsets share no tuple, because the ranges of ``r`` or of the
#   shape parameter of any 2 differ. Each keeps only its valid tuples: those with a density of at least 2^-1000 at the
#   root and an interval inside the support. For the Irwin-Hall CDF, the root must also lie in the lower half of the
#   support.
# - `GumbelQuantileFunction` (2.10.3) has 3 subsets, 2 of which share 1 tuple, at ``d1 = d2 = 2^-30``.
# - An activation function (2.11) other than `LeakyReLU` (2.11.7), `LogisticSigmoid` (2.11.8) and `ReLU` (2.11.9) has 3
#   subsets, which share no tuple. Unless the formula sets its own counts, the subsets hold:
#   - 250 tuples with the root right of the activation's origin;
#   - 250 with it left of the origin;
#   - 100 with it at the origin.
#   `GaussianErrorLinearUnit` (2.11.1), `Swish` (2.11.2) and `Mish` (2.11.5) keep only the tuples whose interval leaves
#   out their 2nd root at ``c = 0``: 116, 142 and 141 of the subset left of the origin.
#   `GaussianErrorLinearUnit` also keeps only 84 of the subset at the origin, because for ``a`` below -38 its value at
#   ``a`` underflows to 0.
# - `PulseWave` (2.12.4) has 81 candidates from the sweep of ``d`` and 76 from the sweep of ``n``, which meet at 1
#   tuple.
# - `SawtoothWaveFourierPartialSum` (2.12.8) keeps every tuple of its 2 recipes at the level 0. Of its other recipes, it
#   keeps the tuples whose function has opposite signs at the 2 bounds:
#   - 104 of 130 with a root above the center of 1 climb;
#   - 122 of 150 with many climbs;
#   - 51 of 60 on 1 falling line.
# - `DaubechiesD4ScalingFunction` (2.13.2) and `DaubechiesD4Wavelet` (2.13.3) keep the tuples whose level lies between
#   the function's values at the 2 bounds:
#   - the scaling function keeps 52 of the 54 tuples of its recipe for the rise to the peak, and all 130 of its recipe
#     for the fall from it;
#   - the wavelet keeps 55 of the 69 tuples of its recipe for the rise to the highest peak, and 73 of the 130 of its
#     recipe for the fall from it, where a negative level is valid only when the interval ends at the minimum.
# - `DampedOscillation` (2.13.4) keeps the tuples with a negative value at the upper bound and a decay by at most
#   10^150: 97 of 330 at the level 0, and 117 of 200 above it.
# - `RickerWavelet` (2.13.5) keeps every tuple of its recipes with a level of at least 0, and 109 of the 110 tuples of
#   its recipe with a level below 0: those whose function lies above the level at the upper bound.
# - `MorletWavelet` (2.13.6) keeps the tuples with a negative value at the upper bound: 172 of 320 at the level 0, and
#   189 of 190 above it.
# - `KaiserWindow` (2.13.8) keeps the tuples whose level lies above the window's value at the upper bound: 129 of 130 on
#   the flank, 129 of 130 at a low level, and every tuple at the jump.
# - The recipes of a formula of science, engineering and finance (2.14) have no tuple in common, and the formula keeps
#   every tuple, with these exceptions:
#   - `AnnuityValueAgainstTheInterestRate` (2.14.2): 398 of 400, those with the root inside the interval;
#   - `BlackScholesPriceAgainstTheVolatility` (2.14.3): 383 of 400, those with the root inside the interval and an
#     option price at the root that is not too low;
#   - `LennardJonesAndMiePotentials` (2.14.5): 138 of 160 at the zero, 123 of 170 on the wall and 109 of 152 on the
#     tail, those with the root inside the interval and a power that is not too high for the upper bound.
# - `AckleyFunction` (2.15.1) keeps only the tuples whose function lies above the level at the upper bound: 149 of the
#   150 tuples of its recipe "On the rising waves", and 241 of the 524 tuples of its recipe "On the flat end", where the
#   function falls below the level at the bottom of every wave.
# - `SchwefelFunction` (2.15.2) keeps 207 of the 360 tuples of its recipe with high levels: those whose level lies below
#   the last crest.
# - `GriewankFunction` (2.15.3) has 2 subsets that share 1 tuple, at ``d = 2``.
# - `RastriginFunction` (2.15.5) keeps only the tuples whose function lies above the level at the upper bound: 82 of the
#   110 tuples of its recipe "Between high waves".
# - `LevyFunction` (2.15.7) keeps only the tuples whose function lies above the level at the upper bound: 54 of the 66
#   tuples of its recipe "Between waves", and 128 of the 130 tuples of its recipe "Waves in a small part of the
#   interval".
# - `LogPeriodicOscillation` (2.16.8) and `PompeiuFunction` (2.16.9) each have 2 sweeps, which meet at 1 tuple that
#   counts once. The recipes of the other pathological functions (2.16) without a subset grid do not meet.
CANDIDATE_COUNTS = [
    pytest.param((2, 1, 1, 1), 5 * (31 + 12) + 101 - 3, id="linear_plus_even_power"),
    pytest.param((2, 1, 1, 2), 4 * 43, id="linear_plus_odd_power"),
    pytest.param((2, 1, 1, 3), 4 * (31 + 12), id="linear_plus_sum_of_even_powers"),
    pytest.param((2, 1, 1, 4), 3 * 43, id="linear_plus_sum_of_odd_powers"),
    pytest.param((2, 1, 1, 5), 9 * 25, id="one_sided_linear_plus_power"),
    pytest.param((2, 1, 1, 6), 150, id="quintic"),
    pytest.param((2, 1, 2, 1), 180 - 1, id="chebyshev_1st_kind"),
    pytest.param((2, 1, 2, 2), 180 - 1, id="chebyshev_2nd_kind"),
    pytest.param((2, 1, 2, 3), 180 - 1, id="legendre"),
    pytest.param((2, 1, 2, 4), 500 - 4, id="gegenbauer"),
    pytest.param((2, 1, 2, 5), 500 - 4, id="jacobi"),
    pytest.param((2, 1, 2, 6), 45 - 1, id="hermite"),
    pytest.param((2, 1, 2, 7), 23 - 1, id="laguerre"),
    pytest.param((2, 1, 2, 8), 12 - 1 + 8 + 5, id="bernoulli"),
    pytest.param((2, 1, 2, 9), 63 - 1, id="wilkinson"),
    pytest.param((2, 1, 2, 10), 20 - 1, id="second_wilkinson"),
    pytest.param((2, 1, 2, 11), 130 + 158 + 166, id="associated_legendre"),
    pytest.param((2, 1, 2, 12), 100 + 120 + 150, id="generalized_laguerre"),
    pytest.param((2, 1, 2, 13), 236 + 101 + 125, id="euler"),
    pytest.param((2, 2, 1), 126 + 98 + 208, id="secular_equation"),
    pytest.param((2, 2, 2), 151 + 147, id="rational_chebyshev_function"),
    pytest.param((2, 2, 3), 180 + 140 + 120, id="serpentine_curve"),
    pytest.param((2, 2, 4), 90 + 100 + 120, id="runges_function"),
    pytest.param((2, 2, 5), 80 + 200 + 120 + 130 - 2, id="hyperbola"),
    pytest.param((2, 3, 1), 241, id="signed_power_1"),
    pytest.param((2, 3, 2), 241, id="signed_power_2"),
    pytest.param((2, 3, 3), 161 + 209, id="near_edge_power"),
    pytest.param((2, 3, 4), 489, id="near_pole_power"),
    pytest.param((2, 3, 5), 121, id="signed_reciprocal_power"),
    pytest.param((2, 3, 6), 300, id="far_root_reciprocal_power"),
    pytest.param((2, 3, 7), 101 + 71 + 150 - 1 - 10, id="far_edge_power"),
    pytest.param((2, 4, 1), 151 + 300 - 5, id="exponential"),
    pytest.param((2, 4, 2), 150, id="logarithm"),
    pytest.param((2, 4, 3), 279 + 81, id="lambert_w_equation"),
    pytest.param((2, 4, 4), 300, id="gompertz_function"),
    pytest.param((2, 4, 5), 130 + 30, id="binary_entropy_function"),
    pytest.param((2, 4, 6), 110 + 77 + 71 + 50 + 119, id="lambert_w_function"),
    pytest.param((2, 5, 1), 110 + 112 - 1, id="sine"),
    pytest.param((2, 5, 2), 201, id="cosine"),
    pytest.param((2, 5, 3), 150, id="tangent_between_poles"),
    pytest.param((2, 5, 4), 176, id="tangent_across_poles"),
    pytest.param((2, 5, 5), 130 + 67 + 150 + 120 + 73, id="secant"),
    pytest.param((2, 5, 6), 1 + 100, id="inverse_sine"),
    pytest.param((2, 5, 7), 241 + 595 - 9, id="inverse_tangent"),
    pytest.param((2, 6, 1), 151, id="hyperbolic_sine"),
    pytest.param((2, 6, 2), 151, id="hyperbolic_cosine"),
    pytest.param((2, 6, 3), 161 + 514 - 4, id="hyperbolic_tangent"),
    pytest.param((2, 6, 4), 158 + 190, id="hyperbolic_cotangent"),
    pytest.param((2, 6, 5), 130 + 120 + 140, id="hyperbolic_secant"),
    pytest.param((2, 6, 6), 120 + 130 + 27, id="hyperbolic_cosecant"),
    pytest.param((2, 6, 7), 161, id="inverse_hyperbolic_sine"),
    pytest.param((2, 6, 8), 150, id="inverse_hyperbolic_cosine"),
    pytest.param((2, 6, 9), 141, id="inverse_hyperbolic_tangent"),
    pytest.param((2, 7, 1, 1), 12 + 120 - 8 + 75, id="normalized_sinc_function"),
    pytest.param((2, 7, 1, 2), 45 + 129 + 179 + 86, id="dirichlet_kernel"),
    pytest.param((2, 7, 1, 3), 80 + 100 + 141 + 80, id="fejer_kernel"),
    pytest.param((2, 7, 1, 4), 38 + 90 + 90 + 121 + 160, id="lanczos_kernel"),
    pytest.param((2, 7, 2, 1), 106 + 40 + 100 + 60, id="gamma_function"),
    pytest.param((2, 7, 2, 2), 150 + 102, id="stirlings_approximation"),
    pytest.param((2, 7, 2, 3), 150 + 78 + 158, id="digamma_function"),
    pytest.param((2, 7, 2, 4), 144 + 40 + 68 + 41 + 152, id="log_gamma_function"),
    pytest.param((2, 7, 2, 5), 110 + 280, id="barnes_g_function"),
    pytest.param((2, 7, 2, 6), 60 + 119 + 156 + 131, id="reciprocal_gamma_function"),
    pytest.param((2, 7, 2, 7), 81 + 120 + 142, id="hadamards_gamma_function"),
    pytest.param((2, 7, 2, 8), 83 + 80 + 106 + 102 + 103 + 61, id="polygamma_function"),
    pytest.param((2, 7, 3, 1), 24 + 21 + 49 + 80 + 72, id="exponential_integral_ei"),
    pytest.param((2, 7, 3, 2), 132 + 118, id="logarithmic_integral_li"),
    pytest.param((2, 7, 3, 3), 170 + 60 + 70, id="sine_integral_si"),
    pytest.param((2, 7, 3, 4), 10 + 200, id="cosine_integral_ci"),
    pytest.param((2, 7, 3, 5), 75 + 90 + 100 + 120 - 2, id="exponential_integral_e_n"),
    pytest.param((2, 7, 4, 1), 170 + 60 + 88, id="fresnel_integral_c"),
    pytest.param((2, 7, 4, 2), 25 + 150 + 50 + 33, id="fresnel_integral_s"),
    pytest.param((2, 7, 4, 3), 70 + 200, id="imaginary_error_function"),
    pytest.param((2, 7, 4, 4), 44 + 28 + 110, id="dawson_function"),
    pytest.param((2, 7, 4, 5), 110 + 95 + 110, id="error_function"),
    pytest.param((2, 7, 5, 1), 33 + 70 + 55 + 99 + 78, id="airy_function_ai"),
    pytest.param((2, 7, 5, 2), 33 + 70 + 96 + 98, id="airy_function_bi"),
    pytest.param((2, 7, 5, 3), 33 + 110 + 60 + 119 + 130, id="derivative_of_the_airy_function_ai"),
    pytest.param((2, 7, 5, 4), 33 + 90 + 70 + 81 + 108, id="derivative_of_the_airy_function_bi"),
    pytest.param((2, 7, 5, 5), 41 + 110 + 60 + 82 + 87, id="scorer_function_gi"),
    pytest.param((2, 7, 5, 6), 71 + 83 + 40 + 68, id="scorer_function_hi"),
    pytest.param((2, 7, 6, 1), 130 + 190 + 96, id="bessel_function_of_the_1st_kind"),
    pytest.param((2, 7, 6, 2), 150 + 190, id="bessel_function_of_the_2nd_kind"),
    pytest.param((2, 7, 6, 3), 207 + 198, id="modified_bessel_function_of_the_1st_kind"),
    pytest.param((2, 7, 6, 4), 177 + 124 + 239, id="modified_bessel_function_of_the_2nd_kind"),
    pytest.param((2, 7, 7, 1), 176 + 109 + 164, id="parabolic_cylinder_function_d"),
    pytest.param((2, 7, 7, 2), 165 + 136 + 102, id="parabolic_cylinder_function_v"),
    pytest.param((2, 7, 8, 1), 120 + 152 + 76 + 91, id="kummer_function_m"),
    pytest.param((2, 7, 8, 2), 122 + 98 + 124, id="tricomi_function_u"),
    pytest.param((2, 7, 8, 3), 149 + 112, id="whittaker_function_m"),
    pytest.param((2, 7, 8, 4), 130 + 131, id="whittaker_function_w"),
    pytest.param((2, 7, 9, 1), 150 + 60 + 250 + 70, id="incomplete_elliptic_integral_of_the_1st_kind"),
    pytest.param((2, 7, 9, 2), 188 + 40 + 138 + 70, id="incomplete_elliptic_integral_of_the_2nd_kind"),
    pytest.param((2, 7, 9, 3), 155 + 106 + 180, id="complete_elliptic_integral_of_the_1st_kind"),
    pytest.param((2, 7, 9, 4), 57 + 110, id="complete_elliptic_integral_of_the_2nd_kind"),
    pytest.param((2, 7, 9, 5), 100 + 40 + 120 + 80 + 70, id="incomplete_elliptic_integral_of_the_3rd_kind"),
    pytest.param((2, 7, 9, 6), 91 + 109 + 100, id="complete_elliptic_integral_of_the_3rd_kind"),
    pytest.param((2, 7, 10, 1), 50 + 170 + 50 + 80, id="jacobi_theta_function_1"),
    pytest.param((2, 7, 10, 2), 45 + 87 + 102 + 82 + 128, id="jacobi_theta_function_3"),
    pytest.param((2, 7, 11, 1), 90 + 70 + 90 + 90, id="jacobi_elliptic_function_sn"),
    pytest.param((2, 7, 11, 2), 80 + 110 + 70 + 90, id="jacobi_elliptic_function_cn"),
    pytest.param((2, 7, 11, 3), 90 + 158 + 100 + 106, id="jacobi_elliptic_function_dn"),
    pytest.param((2, 7, 12, 1), 63 + 49 + 132 + 84 + 113, id="weierstrass_elliptic_function"),
    pytest.param((2, 7, 12, 2), 91 + 61 + 136, id="weierstrass_zeta_function"),
    pytest.param((2, 7, 12, 3), 40 + 114 + 85 + 90, id="weierstrass_sigma_function"),
    pytest.param((2, 7, 13, 1), 108 + 92 + 62 + 70 + 100 - 1, id="riemann_zeta_function"),
    pytest.param((2, 7, 13, 2), 200 + 170, id="polylogarithm"),
    pytest.param((2, 7, 13, 3), 170 + 170, id="clausen_function"),
    pytest.param((2, 7, 13, 4), 57 + 117 + 89 + 72 + 86, id="hurwitz_zeta_function"),
    pytest.param((2, 7, 13, 5), 102 + 90 + 135 + 73, id="dirichlet_eta_function"),
    pytest.param((2, 7, 13, 6), 47 + 82 + 50 + 48 + 108, id="hardy_z_function"),
    pytest.param((2, 8, 1, 1), 200 + 150, id="normal_density"),
    pytest.param((2, 8, 1, 2), 200 + 90, id="student_s_t_density"),
    pytest.param((2, 8, 1, 3), 200 + 90, id="cauchy_density"),
    pytest.param((2, 8, 1, 4), 200 + 90, id="logistic_density"),
    pytest.param((2, 8, 1, 5), 200 + 180, id="laplace_density"),
    pytest.param((2, 8, 1, 6), 100 + 51 + 200 + 29, id="gumbel_density"),
    pytest.param((2, 8, 1, 7), 188 + 168, id="generalized_normal_density"),
    pytest.param((2, 8, 1, 8), 135 + 86 + 149 + 27, id="skew_normal_density"),
    pytest.param((2, 8, 1, 9), 166 + 136 + 171 + 53, id="exponentially_modified_gaussian_density"),
    pytest.param((2, 8, 1, 10), 150 + 71 + 99 + 22 + 36, id="generalized_extreme_value_density"),
    pytest.param((2, 8, 2, 1), 131 + 184, id="gamma_density"),
    pytest.param((2, 8, 2, 2), 83 + 179, id="chi_squared_density"),
    pytest.param((2, 8, 2, 3), 158 + 156, id="log_normal_density"),
    pytest.param((2, 8, 2, 4), 149 + 192, id="weibull_density"),
    pytest.param((2, 8, 2, 5), 158 + 187, id="f_density"),
    pytest.param((2, 8, 2, 6), 206 + 166, id="inverse_gaussian_density"),
    pytest.param((2, 8, 2, 7), 204 + 184, id="inverse_gamma_density"),
    pytest.param((2, 8, 2, 8), 152 + 179, id="log_logistic_density"),
    pytest.param((2, 8, 2, 9), 140 + 179, id="chi_density"),
    pytest.param((2, 8, 2, 10), 90 + 62 + 171 + 110, id="burr_xii_density"),
    pytest.param((2, 8, 3, 1), 88 + 182 + 94 + 94 + 92, id="beta_density"),
    pytest.param((2, 8, 3, 2), 171 + 303, id="von_mises_density"),
    pytest.param((2, 8, 3, 3), 169 + 143, id="logit_normal_density"),
    pytest.param((2, 8, 3, 4), 85 + 84 + 73, id="irwin_hall_density"),
    pytest.param((2, 8, 3, 5), 171 + 171, id="wrapped_cauchy_density"),
    pytest.param((2, 9, 1, 1), 75 + 50 + 75 + 75, id="normal_cdf"),
    pytest.param((2, 9, 1, 2), 100 + 66 + 100 + 100, id="student_s_t_cdf"),
    pytest.param((2, 9, 1, 3), 75 + 50 + 75 + 75, id="cauchy_cdf"),
    pytest.param((2, 9, 1, 4), 75 + 50 + 75 + 75, id="logistic_cdf"),
    pytest.param((2, 9, 1, 5), 75 + 50 + 75 + 75, id="laplace_cdf"),
    pytest.param((2, 9, 1, 6), 75 + 50 + 75 + 75 + 150 + 50 + 75 + 75, id="gumbel_cdf"),
    pytest.param((2, 9, 1, 7), 125 + 83 + 61 + 250, id="generalized_normal_cdf"),
    pytest.param((2, 9, 1, 8), 100 + 66 + 70 + 100 + 100 + 66 + 100 + 100, id="skew_normal_cdf"),
    pytest.param((2, 9, 1, 9), 100 + 66 + 100 + 100 + 100 + 66 + 196 + 100, id="exponentially_modified_gaussian_cdf"),
    pytest.param((2, 9, 1, 10), 60 + 100 + 150 + 47 + 88 - 2, id="generalized_extreme_value_cdf"),
    pytest.param((2, 9, 2, 1), 31 + 100 + 100 + 140, id="gamma_cdf"),
    pytest.param((2, 9, 2, 2), 30 + 95 + 100 + 125, id="chi_squared_cdf"),
    pytest.param((2, 9, 2, 3), 30 + 86 + 80 + 112, id="log_normal_cdf"),
    pytest.param((2, 9, 2, 4), 31 + 100 + 63 + 118, id="weibull_cdf"),
    pytest.param((2, 9, 2, 5), 41 + 120 + 120 + 127, id="f_cdf"),
    pytest.param((2, 9, 2, 6), 30 + 81 + 80 + 121, id="inverse_gaussian_cdf"),
    pytest.param((2, 9, 2, 7), 31 + 100 + 100 + 125, id="inverse_gamma_cdf"),
    pytest.param((2, 9, 2, 8), 31 + 100 + 100 + 121, id="log_logistic_cdf"),
    pytest.param((2, 9, 2, 9), 30 + 100 + 100 + 121, id="chi_cdf"),
    pytest.param((2, 9, 2, 10), 60 + 80 + 165 + 105 - 4, id="burr_xii_cdf"),
    pytest.param((2, 9, 3, 1), 75 + 142 + 146, id="beta_cdf"),
    pytest.param((2, 9, 3, 2), 150 + 75 + 108 + 101, id="von_mises_cdf"),
    pytest.param((2, 9, 3, 3), 75 + 123 + 108, id="logit_normal_cdf"),
    pytest.param((2, 9, 3, 4), 59 + 150 + 108, id="irwin_hall_cdf"),
    pytest.param((2, 9, 3, 5), 150 + 75 + 108 + 101, id="wrapped_cauchy_cdf"),
    pytest.param((2, 10, 1), 180 + 35 + 150, id="tukey_lambda_quantile_function"),
    pytest.param((2, 10, 2), 80 + 168 + 120, id="probit_function"),
    pytest.param((2, 10, 3), 120 + 90 + 130 - 1, id="gumbel_quantile_function"),
    pytest.param((2, 10, 4), 60 + 130 + 30 - 1, id="logit_function"),
    pytest.param((2, 10, 5), 128 + 80 + 130, id="generalized_extreme_value_quantile_function"),
    pytest.param((2, 11, 1), 375 + 116 + 84, id="gaussian_error_linear_unit"),
    pytest.param((2, 11, 2), 250 + 142 + 100, id="swish"),
    pytest.param((2, 11, 3), 250 + 150 + 70, id="softplus"),
    pytest.param((2, 11, 4), 438 + 150 + 100, id="exponential_linear_unit"),
    pytest.param((2, 11, 5), 325 + 141 + 100, id="mish"),
    pytest.param((2, 11, 6), 88 + 88 + 63, id="softsign"),
    pytest.param((2, 11, 7), 201, id="leaky_relu"),
    pytest.param((2, 11, 8), 100 + 110 + 120, id="logistic_sigmoid"),
    pytest.param((2, 11, 9), 130 + 110, id="relu"),
    pytest.param((2, 12, 1), 151, id="heaviside_step"),
    pytest.param((2, 12, 2), 186, id="floor_function"),
    pytest.param((2, 12, 3), 176, id="sawtooth_wave"),
    pytest.param((2, 12, 4), 81 + 76 - 1, id="pulse_wave"),
    pytest.param((2, 12, 5), 84 + 157, id="triangle_wave"),
    pytest.param((2, 12, 6), 81 + 38 + 250 + 150, id="rectified_sine_wave"),
    pytest.param((2, 12, 7), 96 + 137, id="fourier_partial_sum_of_the_square_wave"),
    pytest.param((2, 12, 8), 110 + 104 + 122 + 51 + 50, id="fourier_partial_sum_of_the_sawtooth_wave"),
    pytest.param((2, 12, 9), 156 + 247 - 2, id="butterworth_filter_gain"),
    pytest.param((2, 12, 10), 176 + 255 - 2 + 29, id="chebyshev_filter_gain"),
    pytest.param((2, 12, 11), 83 + 165 + 800 - 2, id="smoothstep"),
    pytest.param((2, 13, 1), 120 + 280, id="tukey_window"),
    pytest.param((2, 13, 2), 52 + 130, id="daubechies_d4_scaling_function"),
    pytest.param((2, 13, 3), 55 + 73, id="daubechies_d4_wavelet"),
    pytest.param((2, 13, 4), 97 + 117, id="damped_oscillation"),
    pytest.param((2, 13, 5), 75 + 120 + 140 + 109, id="ricker_wavelet"),
    pytest.param((2, 13, 6), 172 + 189, id="morlet_wavelet"),
    pytest.param((2, 13, 7), 150 + 130 + 130 + 75, id="cosine_sum_window"),
    pytest.param((2, 13, 8), 129 + 129 + 120, id="kaiser_window"),
    pytest.param((2, 14, 1), 300 + 100, id="diode_in_series_with_a_resistor"),
    pytest.param((2, 14, 2), 398, id="annuity_value_against_the_interest_rate"),
    pytest.param((2, 14, 3), 383, id="black_scholes_price_against_the_volatility"),
    pytest.param((2, 14, 4), 24 + 150 + 120 + 100, id="reduced_van_der_waals_isotherm"),
    pytest.param((2, 14, 5), 138 + 123 + 109, id="lennard_jones_and_mie_potentials"),
    pytest.param((2, 14, 6), 15 + 130 + 80 + 120, id="keplers_equation"),
    pytest.param((2, 14, 7), 65 + 260, id="colebrook_equation"),
    pytest.param((2, 14, 8), 9 + 150 + 190, id="tan_x_equals_x_without_its_poles"),
    pytest.param((2, 14, 9), 90 + 48 + 131 + 45, id="plancks_law"),
    pytest.param((2, 14, 10), 80 + 121 + 90 + 52 + 75, id="morse_potential"),
    # the recipes of similar and of unlike components share 2 tuples, both at K1 = 2 and K2 = 1/2
    pytest.param((2, 14, 11), 100 + 130 + 120 - 2, id="rachford_rice_equation"),
    pytest.param((2, 15, 1), 150 + 149 + 241, id="ackley_function"),
    pytest.param((2, 15, 2), 200 + 207, id="schwefel_function"),
    pytest.param((2, 15, 3), 120 + 140 + 135 - 1, id="griewank_function"),
    pytest.param((2, 15, 4), 50 + 116 + 110, id="gramacy_lee_function"),
    pytest.param((2, 15, 5), 150 + 82 + 150, id="rastrigin_function"),
    pytest.param((2, 15, 6), 20 + 150 + 96, id="forrester_function"),
    pytest.param((2, 15, 7), 130 + 54 + 128, id="levy_function"),
    # at d = 1, the recipe of a few periods shares 2 tuples with a recipe of low levels, at n = 1, and 2 tuples with the
    # recipe of many periods, at n = 32
    pytest.param((2, 15, 8), 60 + 60 + 73 + 95 - 2 - 2, id="shubert_function"),
    pytest.param((2, 15, 9), 89 + 138 + 107 + 138, id="michalewicz_function"),
    pytest.param((2, 15, 10), 80 + 120 + 80 + 65 + 80, id="styblinski_tang_function"),
    pytest.param((2, 16, 1), 26 + 60 + 375 - 1 - (7 + 15 - 1), id="weierstrass_function"),
    pytest.param((2, 16, 2), 96 + 60, id="riemann_non_differentiable_function"),
    pytest.param((2, 16, 3), 34 + 19 + 875 - 1, id="takagi_landsberg_function"),
    pytest.param((2, 16, 4), 113 + 41 + 500 + 192 - 20 - 3, id="cantor_function"),
    pytest.param((2, 16, 5), 197 + 51 + 60, id="minkowski_question_mark_function"),
    pytest.param((2, 16, 6), 97 + 500 + 400 - 1 - 4, id="salem_singular_function"),
    pytest.param((2, 16, 7), 241 + 41 + 650 - 1 - 16 - 6, id="chirp"),
    pytest.param((2, 16, 8), 131 + 41 - 1, id="log_periodic_oscillation"),
    pytest.param((2, 16, 9), 59 + 49 - 1, id="pompeiu_function"),
    pytest.param((2, 16, 10), 111 + 127 + 1000 + 46 - 3 - 10, id="non_analytic_smooth_function"),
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
    """A formula gives its expected number of candidates, and at ``c = 0`` each candidate is negative at one bound of
    its interval and positive at the other."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act --------------------------
    candidates = formula.build_all_candidates()

    # --- assert -----------------------
    assert len(candidates) == n_candidates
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
