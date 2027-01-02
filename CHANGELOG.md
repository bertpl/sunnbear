# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased

### Added

### Changed

- Move "Log-periodic swings" to the new subcategory "Irregular root" (cat. 3), which changes the ids of its test problems

### Deprecated

### Removed

### Fixed

### Security

## 0.4.59 (2027-01-02)

### Added

- Add an optional `n_tuples` to every `ParamRecipe`, to keep an evenly spread subset of its tuples

### Changed

- Ship precomputed tuples for every recipe of the catalog with `n_tuples`, to give every platform the same test problems
- Replace `ParamRecipe.tuples` with `Formula.build_param_tuples`, to leave out tuples that the formula rejects
- Pick the tuples of a recipe with `n_tuples` only from valid combinations, and spread them evenly along each parameter, replacing most test problems of categories 2 and 3
- Lower the smallest `n_tuples` from `2^d` to `2*d`, for `d` parameters with several values
- Lower the `n_tuples` of 75 recipes of category 2, to limit the growth of the catalog
- Change the steps or the size of 22 `ParamProductGrid` recipes, to make their test problems differ more

### Removed

- Remove `ParamSubsetGrid` and `RecipeKind.SUBSET_GRID` in favor of `ParamProductGrid` with `n_tuples`

### Fixed

- Fix a loss of accuracy in the secant, Planck's law, the F CDF and the exponentially modified Gaussian CDF, for a few test problems
- Fix the parameter conditions of 7 formulas to keep function values from underflowing toward the bounds of the interval, replacing many test problems of 11 recipes

## 0.4.58 (2027-01-01)

### Changed

- Require max-div ≥ 0.24.4 to speed up suite selection of `sb-1024a` and `sb-1024b`

## 0.4.57 (2026-12-31)

### Changed

- Compute some steps of `LZ1`, `LZ2` and `LZ4` as their articles state them, instead of our own numerically more robust versions, which changes their evaluation counts
- Loosen parameter conditions that only prevented overflow and underflow in solvers, adding test problems to 13 formulas
- Extend the parameter ranges of 11 formulas to cover a wider range of difficulties, replacing many of their test problems
- Replace the parameter `q` of `JacobiThetaFunction1` by `q1 = 1 - q` for accuracy near `q = 1`, changing the ids of its test problems
- Pick the tuples of `ParamSubsetGrid` with max-div to spread them more evenly, replacing most test problems of categories 2 and 3
- Allow every `n_tuples` from the number of corners to the number of all combinations in `ParamSubsetGrid`

## 0.4.56 (2026-12-30)

### Changed

- Require max-div ≥ 0.24.1, and use 16-bit distance storage for suite selection of `sb-1024b`

## 0.4.55 (2026-12-29)

### Added

- Add 75 formulas to the standard function families (cat. 2), such as 41 special functions
- Add `CandidateValidationSettings.max_abs_function_value`, the largest magnitude of a valid test problem's function values
- Add modified versions of 7 published test problems
- Add 3 citations of earlier methods to the modAB solvers

### Changed

- Require snuffled == 0.2.2
- Require max-div ≥ 0.24.0, and use 16-bit distance storage for suite selection of `sb-1024a`
- Move "Split slope - linear" to the activation functions (cat. 2) as "Leaky ReLU", which changes the ids of its test problems and of those of 3 other formulas
- Merge the subcategories of the zeta functions and the polylogarithm, which changes the ids of the test problems of the Riemann zeta function and the Clausen function
- Renumber 12 formulas of the standard function families (cat. 2), which changes the ids of their test problems
- Rewrite the LaTeX expressions of 85 formulas, mostly as a known function minus its value at the root
- Extend the recipes of 12 formulas of the standard function families (cat. 2) to wider intervals and roots in more extreme places, which replaces many of their test problems
- Extend the recipes of the densities and CDFs of 18 probability distributions (cat. 2) to wider intervals, which replaces many of their test problems
- Replace `Formula.is_param_tuple_valid` with `Formula.check_param_tuple_validity`, which also gives the violated condition
- Move `param_conditions` from `FormulaPresentation` to `Formula`, as a tuple of `ParamConditionsEnum` classes
- Rename `FormulaInspection.param_conditions` to `param_condition_notes`
- Name the violated condition in the error for a test problem id with invalid parameter values

### Fixed

- Limit the function values of test problems to 10^150, at the bounds of their interval and inside it, which narrows the c-range of some test problems and removes others
- Fix `LZ4` taking unnecessarily many function evaluations on functions with extremely small slopes

## 0.4.54 (2026-12-26)

### Added

- Add 35 formulas to the standard function families (cat. 2), such as 12 special functions and 6 optimization test functions
- Add 8 published test problems to the catalog

### Changed

- Require snuffled == 0.2.0
- Allow the benchmark suites to hold test problems with a root next to an interval bound
- Extend the recipe of the cosine to roots closer to the lower bound of the interval
- Reorder the standard function families (cat. 2), which changes the ids of most of their test problems
- Add a "PDF - " or "CDF - " prefix to the names of the subcategories of the continuous probability densities and the continuous cumulative distributions
- Move published test problems to the publication that printed them first, which changes the ids of most published test problems

### Removed

- Remove the modified version of 1 published test problem

## 0.4.53 (2026-12-23)

### Added

- Add 3 published test problems to the catalog
- Add `CandidateValidationSettings` to `sunnbear.inspect.pipeline`, which holds the settings that candidate validation applies
- Add `TestProblemInspection.compute_endpoint_value_ratios`, which gives the 2 ratios that decide a test problem's c-range
- Add `BenchmarkSuitesBuildDetails.compute_suite_selection_distance`, the distance between 2 test problems that the selection of the a-series and the b-series uses
- Add `SolverConfigInspection.core_group` and `SolverConfigInspection.core_configs_by_group`, which group the core solver configs by the idea behind their method

### Changed

- Move published test problems to the publication that printed them first, and sort the publications by date, which changes the ids of most published test problems
- Replace `FormulaInspection.effect_of_c_sentence` with `FormulaInspection.effect_of_c`, whose `sentence` gives the same text
- Rewrite the descriptions of the parameter recipes, so that each says what its recipe covers

### Removed

- Remove `MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO` from `sunnbear.inspect.pipeline`; `CandidateValidationSettings` holds it

## 0.4.52 (2026-12-22)

### Added

- Add `FormulaInspection.stable_id`, an internal id that a formula of the catalog keeps when it is renumbered
- Add `PublicationRole.PRECEDES`, the role of a publication of an earlier method that a solver's method builds on

## 0.4.51 (2026-12-22)

### Added

- Add `FeatureSubBlock.has_equal_feature_weights` and `FeatureSubBlockScales.scale_per_feature`
- Add `SolverPresentation`, `SolverConfigPresentation`, `SolverCitation` and `PublicationRole` to `sunnbear.inspect.presentation`, which declare a solver's names and citations and each config's summary
- Add `SolverConfigInspection` to `sunnbear.inspect.solvers`, which gives a solver config's names, summary and cited publications
- Add Le's algorithm LZ4 (1985), `sunnbear.solvers.LZ4`
- Add Le's algorithm LZ2 (1985), `sunnbear.solvers.LZ2`
- Add Le's algorithm LZ1 (1985), `sunnbear.solvers.LZ1`
- Add Le's algorithm LZ3 (1985), `sunnbear.solvers.LZ3`
- Add Zhang's method as corrected by Stage (2013), `sunnbear.solvers.ZhangStage`

### Changed

- Add `anderson_bjorck`, `lz4` and `zhang_stage[variant='midpoint_only']` to the core solver configs, which characterize the test problems
- Give each core solver config's geomean ratio an equal weight in the diversity features that suite selection compares
- Move `readable_name`, `summary` and `core_short_name` from `Solver` and `SolverConfig` to `SolverPresentation` and `SolverConfigPresentation`
- Move `Publication` from `sunnbear.problems` to `sunnbear.publications`

## 0.4.50 (2026-12-21)

### Added

- Add `max_benchmarkable_bound_to_width_ratio_for`, which returns the largest bound-to-width ratio of an interval that `compute_xtol_range` accepts
- Add `MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO` to `sunnbear.inspect.pipeline`: the largest bound-to-width ratio of an interval that candidate validation accepts
- Add `CharacterizationResults.max_resulting_n_fevals_eff_per_config` and the column `max_resulting_n_fevals_eff` of `n_fevals_table`: each core solver config's largest `n_fevals_eff` on each candidate
- Add `CharacterizationResults.solver_ids`, which gives the order of the core solver configs in `n_incorrect_solves_per_config` and `max_resulting_n_fevals_eff_per_config`
- Add `BenchmarkSuite.load_detailed_results`, which loads every solve of the core solver configs on a built-in benchmark suite as `BenchmarkSuiteDetailedResults`, and `BenchmarkSuiteDetailedResults.to_results`, which gives those solves as a results table
- Add `FeatureSubBlock`, which names the groups of diversity features that share 1 divisor in the scaled matrix, and `DiversityFeatureFactory.sub_block_slices`, which gives each group's columns in that matrix

### Changed

- Reword the description of the category "User-defined functions"
- Limit the parameters of "Recursive wobble 2" so that its values span at most about 300 decades
- Raise `MAX_FEVALS_FACTOR`, the evaluation budget of every solve in multiples of bisection's evaluation count, from 4 to 8
- Remove the upper bound of the EDI range of `DifficultyTier.D`
- Change the diversity features that suite selection compares: the EDI stays a feature, the other solver features become log ratios to the EDI, and the features are scaled per `FeatureSubBlock`
- Replace `FeatureBlockScales` with `FeatureSubBlockScales`, which holds 1 scale per `FeatureSubBlock`, and rename `DiversityFeatureFactory.fit_block_scales` and `CharacterizationResults.block_scales` to `fit_sub_block_scales` and `sub_block_scales`

## 0.4.49 (2026-12-20)

### Added

- Add `SharedFunctionGroup` and the required `SharedFunctionPresentation.group`, and list the shared functions group by group
- Add the shared function "Centered uniform noise", pseudo-random noise in [-1, 1)
- Let a shared function's definition use other shared functions, and add `SharedFunctionPresentation.used_shared_function_presentations`, which lists them
- Add the shared functions "Smooth uniform noise" and "Log-scale smooth noise"
- Add 3 formulas with log-scale smooth noise to the purpose-built functions (cat. 3)
- Add the formula "Line times exponential" to the purpose-built functions (cat. 3)
- Add the category "Jumps and staircases" to the purpose-built functions (cat. 3), with the formula "Line times stepped exponential"
- Add the formula "Far-edge power" to the standard function families (cat. 2)

### Changed

- Write "Line with noise" and "Log-uniform noise steps" with the centered uniform noise, which doubles the noise of "Line with noise"
- Rename `shared_function_presentations` of `FormulaPresentation` and `FormulaInspection` to `used_shared_function_presentations`, which also lists the shared functions used through other shared functions
- Lower the parameter limits of "Log-periodic swings", "Log-uniform noise steps" and "Signed power exponential"
- Shorten the descriptions of the categories "Root behavior" and "Function behavior"
- Rename the formula "Far-root power" to "Far-root reciprocal power"

## 0.4.48 (2026-12-19)

### Added

- Add `load_benchmark_suite`, `BenchmarkSuite.load_test_problems` and `load_test_problems`, to load a built-in benchmark suite and calibrated test problems

### Changed

- Set `is_bracketing` to `True` in `BracketingSolver`, so that a subclass no longer needs to set it

## 0.4.47 (2026-12-19)

### Added

- Add 8 formulas to the purpose-built functions (cat. 3)
- Add `ShiftsSinePhase`, the effect of `c` that shifts the phase of a sine

### Changed

- Define the signed power and the split power as 0 at `x = 0`
- Show a formula's definitions after `f(x, c)`, in the order in which they are used, with those of its shared functions, and with those that apply `c` last
- Change the items of `FormulaLatex.definitions` from pairs of texts to `DefinitionLatex` objects
- Rename the category "Many asymmetric roots" to "Many non-simple roots"
- Apply `c` in 9 published formulas and 1 modified version by scaling x or by shifting the function along the y-axis
- Let `c` shift the phase of the sine in "Ill-behaved function 10" of Oliveira, Takahashi (2021)

### Removed

- Remove the modified versions of the published test problems that are valid

## 0.4.46 (2026-12-17)

### Added

- Add 5 formulas to the purpose-built functions (cat. 3)

### Changed

- Extend the one-sided discontinuity with a step on its other side and a parameter for its value at the jump, and rename it to "Line with discontinuous root"
- Write the shifted x as `u` in the LaTeX of 12 formulas
- Revise the descriptions and notes of the shared functions
- Revise the descriptions of 22 formulas of the continuous cumulative distributions
- Add 36 test problems to the non-analytic smooth function

### Fixed

- Change recursive wobble 2 to a signed power of recursive wobble 1, with the power as a new parameter `p`, and adjust the recipes of recursive wobble 1 for consistency

## 0.4.45 (2026-12-16)

### Added

- Add 13 formulas: 5 to the standard function families (cat. 2) and 8 to the purpose-built functions (cat. 3)
- Add the shared functions of the catalog's formulas, such as the signed power, to `sunnbear.inspect`, with the KaTeX macros that render their LaTeX commands

### Changed

- Remove the parameter `eps` from the Minkowski question-mark function and the non-analytic smooth function

### Fixed

- Fix `TestProblemInspection.describe_function_curve` raising an error for a narrow x-range

## 0.4.44 (2026-12-14)

### Added

- Add `xtols_of_mc_tuples` to `TestProblemInspection`, which returns a benchmark run's `xtol` for each tuple of the shipped Monte Carlo tuple set, for a run at `run_benchmark`'s default `n_bisection_fevals`

## 0.4.43 (2026-12-14)

### Added

- Add the first 5 formulas of category 3, each with an asymmetric root

### Changed

- Reduce the number of test problems of each formula of the continuous cumulative distributions
- Change the number of test problems of 32 other formulas of the standard function families

### Fixed

- Fix the benchmark suites holding test problems whose function is linear for more than 10 % of the values of `c`
- Fix a decimal `ParamAxis` that crosses 0 giving a value such as 2.2e-16 where 0 belongs

## 0.4.42 (2026-12-12)

### Changed

- Require max-div ≥ 0.23.0

## 0.4.41 (2026-12-12)

### Added

- Add `FormulaInspection` and `TestProblemInspection` to `sunnbear.inspect.problems`: 2 classes that give what a reader sees of a formula and of a test problem

### Changed

- Move a formula's `presentation` and `effect_of_c` from class attributes of `Formula` to a subclass of `FormulaPresentation`, and move `FormulaPresentation`, `EffectOfC` and the other classes that such a subclass uses from `sunnbear.problems` to `sunnbear.inspect.presentation`
- Replace `Formula.params` with `param_names`, and replace the LaTeX methods of `Formula` with methods of `FormulaPresentation` that return a `FormulaLatex`

### Removed

- Remove `describe_function_curve`, `compute_curve_shifts_per_unit_of_c` and `compute_c_values_of_mc_tuples` from `sunnbear.inspect.problems`; `TestProblemInspection` gives their results, and `FormulaInspection` gives the curve shifts of a `CandidateTestProblem`

## 0.4.40 (2026-12-12)

### Added

- Add `compute_c_values_of_mc_tuples` to `sunnbear.inspect.problems`, which returns a test problem's value of c for each shipped MC tuple
- Add `compute_curve_shifts_per_unit_of_c` to `sunnbear.inspect.problems`, which returns how far a test problem's curve moves per unit of c, for the formulas that declare those shifts

### Changed

- Change `EffectOfC` from an enum into a base class with a subclass per way of applying c

### Fixed

- Fix the summaries of 2 published test problems, which placed their jump or their flat point at the wrong value of x

## 0.4.39 (2026-12-11)

### Added

- Add `mc_tuple_index` to `describe_function_curve`, to describe a test problem's curve at the c that a benchmark run uses for that MC tuple
- Add `x_start` and `x_end` to `describe_function_curve`, to describe a test problem's curve over another x-range than its interval

## 0.4.38 (2026-12-11)

### Added

- Add the roots of a test problem's curve, where its function changes sign, to `FunctionCurveDescription`

### Fixed

- Fix the citations of 24 publications of the published test problems, which changes 6 of their citation keys

## 0.4.37 (2026-12-11)

### Changed

- Give each benchmark suite size a minimum share of the time of the internal benchmark suite pipeline's suite selection

## 0.4.36 (2026-12-10)

### Added

- Add each benchmark suite's EDI bins, with its number of bins without a test problem, to the build details
- Add each benchmark suite's L1 diversity and the separations of its test problems to the build details

### Changed

- Spread the test problems of each benchmark suite of the a-series and the b-series over EDI bins, 1 per bin, in the suite selection of the internal benchmark suite pipeline
- Make the suite selection of the internal benchmark suite pipeline favor test problems of different formulas and categories in the a-series and the b-series
- Select each benchmark suite of the b-series for its own diversity and for its distance to the a-series' benchmark suite of the same size

### Removed

- Remove `QuotaFulfillment`, `SuiteSelectionDetails.quota_fulfillments` and `BenchmarkSuitesBuildDetails.suite_quota_counts` from `sunnbear.inspect.pipeline`

## 0.4.35 (2026-12-09)

### Added

- Add the continuous cumulative distributions to category 2, with 9 distributions of whole-line support, 9 of half-line support and 5 of bounded support

### Changed

- Rename the aliases of the a-series' benchmark suites to `sb-xlarge` (`sb-1024a`) through `sb-xsmall` (`sb-64a`), and give `sb-1024a` the alias `sb-default`
- Shorten the names of the Chebyshev polynomials, of the categories "Articles of solvers that sunnbear implements" and of the sources with 4 or more authors

## 0.4.34 (2026-12-08)

### Added

- Add `DiversityFeatureFactory.gpq_feature_names` and `DiversityFeatureFactory.snuffled_feature_names`, and export `SOLVERS_GPQ_LEVELS` from `sunnbear.inspect.pipeline`

### Changed

- Compute the continuous probability densities from shared helpers, which the cumulative distributions of a later version reuse; GELU and the skew normal and EMG densities change slightly (by up to about 1e-11 relative), as the new implementation is more accurate

## 0.4.33 (2026-12-08)

### Changed

- Test the special functions of the test problems against mpmath

## 0.4.32 (2026-12-08)

### Changed

- Change `generate_mc_tuples` to refine each size's new tuples in 2 passes, and to give the larger sizes a larger share of its iterations; the same arguments give a different tuple set
- Rename the arguments `n_population` and `n_refinement_random_candidates_per_cell` of `generate_mc_tuples` to `n_cell_selection_candidates_per_free_cell` and `n_refinement_candidates_per_base_tuple`; the first now counts candidates per cell
- Rebuild the MC tuple set with an iteration budget factor of 6; every test problem's characterization changes with it

### Removed

- Remove `MCTuples.extended_by`

## 0.4.31 (2026-12-07)

### Changed

- Rename `MCTuplesBitStats` to `MCTuplesEntropyStats` and `MCTuples.bit_stats()` to `MCTuples.entropy_stats()`, with their fields renamed to match
- Speed up each iteration of `generate_mc_tuples` by about 10 %; the same arguments give a slightly different tuple set
- Change how `generate_mc_tuples` draws its candidate base tuples, lower its default `n_population`, and give its selection solve more iterations at a given `iteration_budget_factor`, so that a factor of 1 still takes about 1 h; the same arguments give a different tuple set

### Fixed

- Fix formula f1.99.3.1.6 raising `ZeroDivisionError` at its pole

## 0.4.30 (2026-12-07)

### Added

- Add the continuous probability densities to category 2, with 9 densities of whole-line support, 9 of half-line support and 5 of bounded support
- Add `EffectOfC.SHIFTS_X_DOMAIN_AWARE`, for a formula that shifts its function along the x-axis, or stretches it about an end of its domain when the shift would move that end toward the nearer bound of the interval

### Changed

- Require snuffled ≥ 0.1.12

## 0.4.29 (2026-12-06)

### Added

- Add `sunnbear.inspect.problems.describe_function_curve`, which describes a test problem's curve at 1 value of `c` as finite and non-finite pieces

### Removed

- Remove `compute_function_plot_info` and its classes `FunctionPlotSettings`, `FunctionPlotInfo` and `FunctionPlotCurve`

## 0.4.28 (2026-12-06)

### Changed

- Add the parameter's name, such as `c_scale`, as the 1st argument of the marker `\prm` in the formulas' LaTeX

## 0.4.27 (2026-12-05)

### Changed

- Require max-div ≥ 0.22.0
- Change `generate_mc_tuples` to take an `iteration_budget_factor` in place of `t_total_sec`, so that the same arguments give the same tuple set
- Rebuild the MC tuple set with an iteration budget factor of 24; every test problem's characterization changes with it

## 0.4.26 (2026-12-04)

### Added

- Add `ParamRounding.NEAREST_ODD_EVEN_INTEGER`, which rounds an axis's values to odd and even integers in turn, and require a logarithmic notation of a rounded `ParamAxis`

### Changed

- Replace `ParamRounding.round_value` with `round_values`, which rounds the values of a whole grid
- Change the recipes of the Gegenbauer and Jacobi polynomials, with finer steps and wider ranges of their parameters
- Exclude test problems whose function is a straight line from the benchmark suites
- Remove the formula `Linear` and the degree 1 of the named polynomials, which renumbers the simple polynomials

## 0.4.25 (2026-12-03)

### Added

- Add the activation functions family to category 2, with the Gaussian error linear unit, swish, softplus, the exponential linear unit, Mish and softsign

### Changed

- Replace the quartic of the simple polynomials family with a quintic with wider parameter ranges, which changes the ids of its test problems
- Calibrate every test problem's c-range to bounds that are powers of `2^0.01`, and require both signs of `c` among the c-values that the benchmark samples
- Make the suite selection of the internal benchmark suite pipeline reproducible

## 0.4.24 (2026-12-02)

### Changed

- Add test problems to the simple polynomials, power functions and exponential and logarithm families of category 2, with new formulas: the quartic, the far-root power, the Lambert W equation and the Gompertz function; this changes the ids of the exponential's test problems

## 0.4.23 (2026-12-01)

### Added

- Add `SolverConfig.core_short_name`, a short name that is unique among the core solver configs
- Add `sunnbear.inspect.problems.compute_function_plot_info`, which returns the points of a test problem's curves at given values of `c`, adaptively sampled based on curvature
- Add `sunnbear.inspect.pipeline`, which loads the build details of the benchmark suites and exports the classes that read them
- Add the formula catalog to `sunnbear.problems`, and the benchmark suites, `max_fevals_for` and the construction of the MC tuples to `sunnbear.benchmark`

### Changed

- Replace `TestProblem`'s `c_min` and `c_max` with `c_range`, a `CRange`, which `sunnbear.problems` now exports

## 0.4.22 (2026-12-01)

### Changed

- Characterize every valid test problem once in the internal benchmark suite pipeline, at 1 of 3 fidelities, without its coarse characterization and spacing stages

## 0.4.21 (2026-11-30)

### Changed

- Update the recipes of 6 more category 2 formulas to use the parameter grid type that generates subsets of a full parameter grid
- Make the spacing stage of the internal benchmark suite pipeline thin each difficulty tier toward its own target number of candidates

## 0.4.20 (2026-11-29)

### Added

- Add a new parameter recipe type that generates subsets of a full parameter grid and adjust existing category 2 formula's recipes where they would benefit

## 0.4.19 (2026-11-28)

### Added

- Add pathological classical functions to the standard function families of the test problems that the internal benchmark suite pipeline builds benchmark suites from

## 0.4.18 (2026-11-27)

### Added

- Add steps and waves to the standard function families of the test problems that the internal benchmark suite pipeline builds benchmark suites from

## 0.4.17 (2026-11-27)

### Added

- Add a series of benchmark suites that hold only published test problems to the internal benchmark suite pipeline

## 0.4.16 (2026-11-27)

### Changed

- Group the benchmark suites into series in the internal benchmark suite pipeline, which now records each suite's quotas and how many of its test problems count toward each

## 0.4.15 (2026-11-26)

### Changed

- Select the largest benchmark suite of each series directly from all valid test problems in the internal benchmark suite pipeline, which no longer selects a shared suite first

## 0.4.14 (2026-11-26)

### Added

- Add `Solver.readable_name`, `Solver.is_bracketing`, `SolverConfig.readable_name` and `SolverConfig.summary`, a sentence that says what a config is

### Changed

- Require a `readable_name` in every `SolverConfig`

## 0.4.13 (2026-11-26)

### Added

- Add trigonometric functions to the standard function families of the test problems that the internal benchmark suite pipeline builds benchmark suites from

## 0.4.12 (2026-11-25)

### Changed

- Spell a parameter value in e-notation where that is shorter, as in `2e+06` for `2000000` and `2e-04` for `0.0002`, and change the degrees and parameter values that the named polynomials sweep; this changes test problem ids

## 0.4.11 (2026-11-25)

### Changed

- Round the scale of the shift along x in the published test problems to a power of 10, sweep the degrees of 5 named polynomials on a logarithmic scale, and write whole numbers without a decimal point in the formulas' LaTeX and in test problem ids; this changes test problem ids

## 0.4.10 (2026-11-24)

### Changed

- Reserve the symbols a and b of the test problems' formulas for the interval's bounds, and name each parameter after its symbol, which changes the ids of 16 formulas' test problems

## 0.4.9 (2026-11-24)

### Changed

- Correct the formula summaries of the test problems so that each holds for every value of `c`, unify the symbols of the formulas' shifted variable and parameters, and hold each publication of the published test problems as a CSL-JSON item

## 0.4.8 (2026-11-23)

### Added

- Add a summary for readers to every formula of the published test problems

## 0.4.7 (2026-11-22)

### Added

- Add parameter conditions and structured publications to the formula catalog, and give the published formulas readable names

## 0.4.6 (2026-11-22)

### Added

- Add to each formula of the test problems its expression and interval in LaTeX, its parameters' symbols, and texts for a reader

## 0.4.5 (2026-11-19)

### Changed

- Merge the difficulty tiers Da and Db of the internal benchmark suite pipeline into 1 tier D, which gets a quarter of every benchmark suite, as A, B and C do

## 0.4.4 (2026-11-19)

### Added

- Add exponential and logarithm functions to the standard function families of the test problems that the internal benchmark suite pipeline builds benchmark suites from
- Add methods to `MCTuplesSize` for a size's LHS lanes and tiles, among them `check_lhs_lanes_and_tiles`, which checks that each LHS lane and each tile holds exactly 1 tuple

### Changed

- Replace the shipped Monte Carlo tuple set with one that holds, at every size n, exactly 1 tuple in each of n equal intervals along u and along v, and in each square of a `sqrt(n)` by `sqrt(n)` grid; this changes benchmark results

## 0.4.3 (2026-11-18)

### Added

- Add hyperbolic functions to the standard function families of the test problems that the internal benchmark suite pipeline builds benchmark suites from

## 0.4.2 (2026-11-17)

### Changed

- Change the sizes of the shipped Monte Carlo tuple set, which `MCTuplesSize` lists, to 4, 16, 64, 256 and 1024; this changes benchmark results

## 0.4.1 (2026-11-15)

### Added

- Add power functions with fractional and negative powers to the standard function families of the test problems that the internal benchmark suite pipeline builds benchmark suites from

## 0.4.0 (2026-11-15)

### Added

- Add standard function families to the test problems that the internal benchmark suite pipeline builds benchmark suites from

### Changed

- Write a negative parameter value in a `ProblemId` as `-2^x` or `-10^x` where that spelling is shorter than the decimal spelling; this changes the ids of 11 shipped test problems

## 0.3.9 (2026-11-07)

### Added

- Add the `benchmark_suites_build_details` data artifact: how the internal benchmark suite pipeline builds benchmark suites from the shipped test problems

### Changed

- Replace the shipped Monte Carlo tuple set with one whose `MCTuplesStats.score`, averaged over the set's sizes, is higher; this changes benchmark results

## 0.3.8 (2026-10-31)

### Added

- Add distillation of the benchmark and calibration suites to the internal benchmark suite pipeline

## 0.3.7 (2026-10-30)

### Added

- Add coarse and full characterization, spacing, core selection and a draft mode to the internal benchmark suite pipeline

## 0.3.6 (2026-10-29)

### Changed

- Require snuffled ≥ 0.1.11

## 0.3.5 (2026-10-28)

### Changed

- Replace the shipped Monte Carlo tuple set with one whose `MCTuplesStats.score`, averaged over the set's sizes, is higher, with improved symmetry properties; this changes benchmark results

## 0.3.4 (2026-10-27)

### Changed

- Replace the shipped Monte Carlo tuple set with one whose `MCTuplesStats.score`, averaged over the set's sizes, is higher; this changes benchmark results

## 0.3.3 (2026-10-25)

### Removed

- Remove `MCTuples.to_xtol_and_c` and `MCTuples.to_c`

### Fixed

- Fix `compute_xtol_range` returning a range in which bisection can spend 1 evaluation more or fewer than `n_bisection_fevals`; the fix narrows the range and changes benchmark results

## 0.3.2 (2026-10-25)

### Changed

- Rename `TestFunction` to `TestProblem`, `FunctionId` to `ProblemId`, the module `sunnbear.functions` to `sunnbear.problems`, the results column `function_id` to `problem_id` and `run_benchmark`'s argument `functions` to `problems`

### Removed

- Remove every name from `sunnbear.problems`, formerly `sunnbear.functions`, except `TestProblem`, `ProblemId`, `XFun` and `XCFun`
- Remove `generate_mc_tuples` from `sunnbear.benchmark`
- Remove the module `sunnbear.stats`
- Remove `FormulaTaxonomyError`, `InvalidParamsError`, `UnknownFormulaError` and `MCTuplesConstructionError` from `sunnbear.exceptions`

## 0.3.1 (2026-10-24)

### Changed

- Rename `Formula.cases` to `Formula.test_cases`, and make the arguments of `FormulaTestCase`'s factory methods keyword-only
- Give 49 formulas of category 1 a parameter `modified`, whose value 1 gives a version of their published test functions that satisfies benchmark suite inclusion conditions

## 0.3.0 (2026-10-23)

### Added

- Add `FormulaSource` and `Formula.source`, which record a formula's publication
- Add `ParamTable`, a `ParamRecipe` that lists its parameter tuples
- Add category 1 of the formula catalog, "Published test functions": 501 formulas from 50 articles, benchmark suites and textbooks

### Changed

- Rename `ParamRecipe` to `ParamGrid`, and make `ParamRecipe` the base class of `ParamGrid` and `ParamTable`

### Fixed

- Fix a formula that calls a function of `math` failing to compile when the formula is first evaluated inside `Solver.solve`

## 0.2.11 (2026-10-21)

### Added

- Add the safeguarded modified Anderson-Björck method of Tomov and Ganchovski (2026), `sunnbear.solvers.ModABSafeguarded`
- Add Ford's Illinois-type Methods 1, 3 and 4, `sunnbear.solvers.Ford`
- Add Ellithy's 4 multi-phase hybrid bracketing algorithms, `sunnbear.solvers.Ellithy`
- Add the `"hyperbolic"` variant of `Brent`, the method of SciPy's `brenth`

### Changed

- Move `solver_cls` from `SolverConfigsDeclaration` to each `SolverConfig`, so that 1 `SolverConfigsDeclaration` subclass can declare the configs of several solver classes
- Rename the config `brent` to `brent[variant='inverse_quadratic']`, and add a required `variant` argument to `Brent`
- Reimplement `TOMS748` from the paper of Alefeld, Potra and Shi (1995), which changes its benchmark results
- Make `toms748[k=1]` the core config of `TOMS748`, which changes how the benchmark characterizes the test functions

## 0.2.10 (2026-10-19)

### Changed

- Require max-div ≥ 0.21.8
- Measure every statistic of `MCTuplesStats` cyclically, with each axis as a circle on which 0 and 1 meet, which changes their values
- Improve the cyclic spread statistics of the tuple sets that `generate_mc_tuples` builds; each size no longer spans the full range of u and of v
- Change how `generate_mc_tuples` corrects the means of its tuple sets, which improves their cyclic spread statistics, most at size 1024
- Rebuild the shipped Monte Carlo tuple set, which improves its cyclic spread statistics at every size; benchmark results on it differ from those on the previous set

## 0.2.9 (2026-10-18)

### Changed

- Declare solver configs in 1 `SolverConfigsDeclaration` subclass per solver class, which lists the configs as `SolverConfig` values
- Rename the `"bracketing_solver"` variant of `Ridders` to `"standard_stopping_criterion"`
- Stop `Brent`, `Chandrupatla`, `TOMS748`, `AndersonBjorck`, `SteffenBrent`, `ModAB` and `CARF` once the interval is at most `2*xtol` wide and return its midpoint, as `Bisection` does, which changes their benchmark results
- Make the `"standard_stopping_criterion"` variant the core config of `Ridders`, which changes the benchmark results of `Ridders`

### Fixed

- Fix `CARF` ending a solve as `SOLVER_ERROR` on functions with tiny values near the root, such as `x^19`, which also changes some benchmark results of `CARF`
- Fix trivially inefficient floating-point operations in `Secant`, `SteffenBrent` and `ModAB`, with results staying bit-identical

## 0.2.8 (2026-10-14)

### Changed

- Require counted-float ≥ 2.8.0
- Rebuild the shipped Monte Carlo tuple set with improved spread statistics; benchmark results on it differ from those on the previous set

## 0.2.7 (2026-10-13)

### Changed

- Raise a `ValueError` in `compute_xtol_range` when the interval lies too far from 0 for its width
- Make the flop counts of `ITP` consistent with its published algorithm
- Change the midpoint that `SteffenBrent` evaluates to the one that reproduces the iterates published by Steffen et al., which changes the benchmark results of `SteffenBrent`

## 0.2.6 (2026-10-13)

### Added

- Add `MCTuples.bit_stats()`, which reports how many bits of information the u values and the v values of a tuple set hold

### Changed

- Make every u value and v value of the tuple sets that `generate_mc_tuples` builds hold at least 50 bits of information, as `MCTuples.bit_stats()` measures them
- Make each size of the tuple sets that `generate_mc_tuples` builds span the full range of u and of v, to within 1/1024 at each end
- Improve the spread statistics of the tuple sets that `generate_mc_tuples` builds
- Rebuild the shipped Monte Carlo tuple set with improved spread statistics; benchmark results on it differ from those on the previous set

## 0.2.5 (2026-10-12)

### Added

- Add the `n_refinement_random_candidates_per_cell` argument to `generate_mc_tuples`

### Changed

- Compute the steps of `Illinois`, `Pegasus` and `AndersonBjorck` as their papers state them, which changes their benchmark results
- Stop `AndersonBjorck` by the stopping rule of its paper, which changes its root estimates and benchmark results
- Make `TOMS748` with `k = 2` and `ITP` with `n_slack = 0` and `variant="paper_experiments"` the core configs of their solvers, which changes how the benchmark characterizes the test functions
- Improve the spread statistics of the tuple sets that `generate_mc_tuples` builds

## 0.2.4 (2026-10-11)

### Changed

- Improve the spread statistics of the tuple sets that `generate_mc_tuples` builds
- Draw each size's `n_population` candidate tuples in `generate_mc_tuples` only in the fine lanes where that size's new tuples can go, so that every candidate can be picked
- Rebuild the shipped Monte Carlo tuple set; benchmark results on it differ from those on the previous set

### Removed

- Remove the `allocation_epsilon` and `on_size_finished` arguments of `generate_mc_tuples`

## 0.2.3 (2026-10-10)

### Added

- Add support for Python 3.15

### Changed

- Rename the parameter of `Interval.is_converged` to `xtol_doubled`

## 0.2.2 (2026-10-09)

### Added

- Add the Illinois solver, `sunnbear.solvers.Illinois`
- Add the Ridders solver, `sunnbear.solvers.Ridders`
- Add the Brent solver, `sunnbear.solvers.Brent`
- Add the Chandrupatla solver, `sunnbear.solvers.Chandrupatla`
- Add the ITP solver, `sunnbear.solvers.ITP`
- Add the TOMS 748 solver, `sunnbear.solvers.TOMS748`
- Add the Pegasus solver, `sunnbear.solvers.Pegasus`
- Add the Anderson-Björck solver, `sunnbear.solvers.AndersonBjorck`
- Add the Secant solver, `sunnbear.solvers.Secant`
- Add the Steffen-Brent solver, `sunnbear.solvers.SteffenBrent`
- Add the modified Anderson-Björck (modAB) solver, `sunnbear.solvers.ModAB`
- Add the Curvature-Adaptive Root Finder (CARF) solver, `sunnbear.solvers.CARF`
- Add gpq(0.1) spread statistics and a `score` property that combines them to `MCTuplesStats`

### Changed

- Change the signature of `generate_mc_tuples`, and give every size of the tuple sets that it builds a mean u and a mean v of exactly 0.5
- Rebuild the shipped Monte Carlo tuple set; benchmark results on it differ from those on the previous set
- Require max-div ≥ 0.21.1

### Fixed

- Fix `gpq` returning NaN at levels very close to 0 or 1, and `owg` returning NaN at a very large |p|

## 0.2.1 (2026-10-05)

### Changed

- `generate_mc_tuples` builds tuple sets with improved spread statistics; its signature changed
- the shipped Monte Carlo tuple set is rebuilt with improved spread statistics; benchmark results on it differ from those on the previous set
- requires max-div ≥ 0.21.0

## 0.2.0 (2026-10-04)

### Added

- Benchmark runs and result summaries: `sunnbear.benchmark.run_benchmark`, `load_results`, `add_derived_results` and `summarize_results`

### Changed

- The enum `MCTuplesSize` replaces `MC_TUPLES_SIZES`
- The shipped Monte Carlo tuple set is rebuilt with improved spread statistics; benchmark results on it differ from those on the previous set
- `gpq` and `owg` are now more robust and accept a wider range of inputs

### Fixed

- A data artifact's manifest names the release that ships it

## 0.1.4 (2026-09-27)

### Added

- `sunnbear.benchmark.load_mc_tuples`: the shipped set of (u, v) tuples that Monte Carlo benchmarks sample from, nested across sizes 32–1024, with its spread statistics and `generate_mc_tuples` to regenerate an equivalent set within a given time

### Removed

- Support for Python 3.11; sunnbear now requires Python 3.12 or later

## 0.1.3 (2026-09-26)

### Added

- `sunnbear.data`: list the package's data artifacts and read their manifests (content hash, versions of the libraries that built them, and the sunnbear function call that generated them)

## 0.1.2 (2026-09-24)

### Changed

- Parameter values that are the same number are equal whatever their notation, and function ids show each value in its shortest notation, e.g. `2^2.0` as `4.0`

### Removed

- `ParamValue`, `DecimalParamValue` and `ExponentialParamValue`; parameter values are plain floats

## 0.1.1 (2026-09-23)

### Changed

- Formulas are numbered by their place in a category tree, e.g. `f2.1.1`; user formulas go under category 99
- Function ids name their parameters, e.g. `f2.1.1[p1=0.2]`

## 0.1.0 (2026-09-23)

### Added

- `sunnbear.stats`: geometric pseudo-quantiles (`gpq`/`owg`) and exact mean pairwise L1 distance
- Test-function framework: formulas whose parameters are swept over grids, a stable id per test function, and a registry that rebuilds a test function from its id
- `FormulaTestCase`: declare the unit tests that check a formula next to the formula's definition
- `Solver`/`BracketingSolver`: base classes for benchmarkable root solvers; each solve has a limit on the number of function evaluations, and its flop count leaves out the flops spent inside the function being solved
- Bracketing solvers accept an interval `[a, b]` where `f` goes from negative at `a` to positive at `b`, or the reverse
- `Bisection` and `RegulaFalsi` reference solvers
- `SolverConfig`: register a solver with fixed init arguments under a stable id, with a role that decides how the benchmark treats it

### Fixed

- Miscellaneous packaging fixes

## 0.0.3 (2026-07-07)

### Added

- Package now ships type information (`py.typed`)
- Python 3.14 support and full PyPI metadata (license, classifiers, description)

### Changed

- Dependency floors raised so declared minimums genuinely support each Python version (numba, numpy, matplotlib, and SPICE-ecosystem packages)
- README badges and splash are now served from the repo / shields.io instead of GitHub Pages

### Security

- Releases now ship SLSA build provenance and a GitHub Release with the changelog excerpt
## 0.0.2 (2025-11-07)

### Changed

- Internal development-workflow changes only; no functional changes

## 0.0.1 (2025-10-12)

### Added

- Initial project setup & framework
