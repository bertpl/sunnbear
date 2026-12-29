# Formula design

These guidelines cover the design of a formula and its recipes, in the standard function families (category 2) and the purpose-built functions (category 3). Category 1 reproduces published test problems as they are, so the guidelines don't apply to it.

A recipe generates the parameter values of a formula, often as a sweep, which runs from a lower to an upper limit in steps. Each combination of values is a parameter tuple, and gives a test problem.

New formulas and recipes follow these guidelines, unless their docstring says why not. A recipe in the catalog whose sweep has a step or a limit that is not round is no example to follow.

## The form of a formula

- **The argument `c` of a formula `f(x, c)` varies a solver's trajectory,** the sequence of x-values at which the solver evaluates `f`. Each solve of a test problem in a benchmark uses a different value of `c`, which usually shifts the function along the x-axis. `c` doesn't have to change how difficult the test problem is.
- **A formula has no scale parameter for x.** The solver's tolerance `xtol` is a fixed fraction of the interval's width, so scaling x together with the interval gives the same test problem.
- **`f` is computed without cancellation next to its root.**
  - Cancellation can make `f` exactly 0 on a band of x-values around the root, and a solver that happens to evaluate `f` inside that band stops there, although it has not found the root.
  - An error of a few units in the last place at the floats directly next to the root is acceptable.
- **A formula adds `tiny_linear_term` only if float64 makes `f` exactly 0 on a band around an isolated root.**
  - The term is the x-value minus the root, times a tiny slope, so it changes sign at the root. It keeps `f` from being exactly 0 on the band around the root, and is too small to matter outside the band.
  - A formula that needs the term adds it at all of its parameter values.
  - If a formula leaves the term out where a reader would expect it, a presentation note says why. The catalog shows that note with the formula.
- **`f` is finite at every x of the interval, for every `c` of the c-range.** Validation evaluates `f` at some x-values only, so it can miss an x at which `f` is infinite or NaN. Check these places:
  - **The root:** a formula that divides by the offset from the root, or sums a series in it, can return NaN exactly at the root.
  - **A pole:** it may lie inside the interval, also when `c` moves it there, as long as no x gives Inf or NaN.
- **A function minus its value at the root shows both values in the expression.** The display is `f(x, c) = F(x - c) - F(r)`, where `F` is the known function itself. `F(r)` does not depend on `c`, so the root is the same point of the curve of `F` for every `c`, and only its place on the x-axis moves, to `r + c`.
- **A level is shown in the expression, not in the definition of the function.** A level is a constant that the formula subtracts from a known function. The display is `f(x, c) = F(x - c) - d`, where `F` is the known function itself. A reader then sees that `f` is this function minus a level.
- **`u` is the x-value after `c` is applied, and `Δ` is the offset from the root.** The expression has `x - c` written out if `c` only shifts x and x occurs once. Otherwise it uses `u`, with its definition below it.
- **A small function that several formulas use is a shared function,** such as the signed power. It has 1 implementation in `math_functions`, and 1 declaration of its notation in `shared_function_presentations`.

## Difficulty

- **A test problem is difficult because of the shape of `f`, never because a solver breaks down in float64.** Some solvers divide 1 function value by another. If 2 values lie too many decades apart, the quotient overflows, and the failed solve says nothing about the solver's method.
- **The search for the c-range keeps |f| at or below 10^150 at both bounds of the interval, for every c.** A formula therefore needs a limit of its own only where |f| can be larger inside the interval, or where 2 values can lie too many decades apart.
- **A formula that limits its parameters to keep a quotient of 2 function values from overflowing takes the limit from `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`** in `math_functions`. The comment at that constant explains how to apply it.

## Recipes

- **The steps and the limits of a sweep are round,** such as 0.05, 10^-3 or 2^-40, not 0.23 or 10^2.4.
- **The exponent of a limit in powers of 2 or 10 is preferably round to about 1 significant digit,** such as 2^30 or 10^-8, not 2^28. 10^1.5, 10^2.5 and an exponent of 15 are fine too.
  - If the difficulty levels off, the range ends at a round value near that point. A range may go a bit beyond that point to reach a round value: 5 to 10% near-duplicates are fine, 50% are too many.
  - Only a technical limit justifies a less round end, such as a function that breaks down beyond 10^12.
- **If a round step doesn't divide the range, the range is extended at 1 end,** to a round value that the steps reach. Either end can move. Prefer an end:
  - where the extension adds no invalid parameter values;
  - where the parameter's effect, such as on the difficulty of the test problems, levels off. This is often the upper end.
- **A sweep may start at a round value that is not valid,** such as 1 for an exponent that must be greater than 1. The formula's `check_param_tuple_validity` then rejects the parameter tuples with that value.
- **Closely related formulas give corresponding parameters the same limits,** unless a technical limit or a clear downside prevents it.
- **Recipes of 1 formula give a parameter the same limits, unless there is a reason for different ones.** Often there is, because recipes cover different regimes of the formula.
- **A range doesn't end, at either side, where a property of the test problems is still seen to change,** unless there is another reason, such as a technical limit. That property can be the difficulty, in either direction, or any other feature. This asks for no extra measurements: it concerns the properties that one looks at anyway.
- **The end of a range never hides an assumption.** If a technical limit keeps a parameter from going further, the formula's condition states that limit and its reason, and the range runs to its natural or a round limit. If a range stops because the difficulty levels off, the recipe's summary says so.
- **A bound of the interval that lies extremely close to the root gives easy test problems.** A range may therefore stop before the bound gets that close, and the recipe doesn't have to give this reason.
- **A recipe may give a few test problems that are nearly the same,** because the selection of the benchmark suites picks test problems that differ from each other.

## Names and texts

- **The name of a formula follows the names of similar formulas in the catalog.** `PARAMETER_NAMES.md` gives the rules for the names of parameters.
- **The kind of a function is written "1st" or "2nd",** as in "Bessel function of the 1st kind". Names of classes and functions in the code keep the words, as in `ChebyshevFirstKindPolynomial`.
- **The summary of a recipe says which behavior the recipe covers.** If a parameter's range needs a reason, that reason is in the recipe's summary or in a presentation note, where a reader of the catalog sees it.
