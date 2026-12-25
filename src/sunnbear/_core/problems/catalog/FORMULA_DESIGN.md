# Formula design

These rules cover the design of a formula and its recipes, in the standard function families (category 2) and the purpose-built functions (category 3). Category 1 reproduces published test problems as they are, so the rules don't apply to it.

A recipe generates the parameter values of a formula, often as a sweep, which runs from a lower to an upper limit in steps. Each combination of values gives a test problem.

New formulas and recipes follow the rules. The sweeps of some existing recipes have a step or a limit that is not round.

## The form of a formula

- **`c` varies a solver's trajectory,** the sequence of x-values at which the solver evaluates `f(x, c)`. Every solve of a test problem in a benchmark takes another `c`, which usually shifts the function along the x-axis. `c` doesn't have to change how difficult the test problem is.
- **A formula has no scale parameter for x.** The solver's tolerance `xtol` is a fixed fraction of the interval's width, so scaling x together with the interval gives the same test problem.
- **`f` is computed without cancellation next to its root.** Cancellation can make `f` exactly 0 on a band of x-values around the root, and a solver that happens to evaluate `f` inside that band stops there, although it has not found the root. An error of a few units in the last place at the floats directly next to the root is acceptable.
- **A formula adds `tiny_linear_term` only if float64 makes `f` exactly 0 on a band around an isolated root.**
  - The term is the distance to the root times a tiny slope. It keeps `f` from being exactly 0 there, and is too small to matter elsewhere.
  - A formula that needs the term adds it at all of its parameter values.
  - Where a reader would expect the term and a formula has none, a presentation note, which the catalog shows with the formula, says why.
- **A small function that several formulas use is a shared function,** such as the signed power. It has 1 implementation in `math_functions`, and 1 declaration of its notation in `shared_function_presentations`.

## Difficulty

- **A test problem is difficult because of the shape of `f`, never because a solver breaks down in float64.** Some solvers divide 1 function value by another. If 2 values lie too many decades apart, the quotient overflows, and the failed solve says nothing about the solver's method.
- **A formula that limits its parameters to prevent such an overflow takes the limit from `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`** in `math_functions`. The comment at that constant explains how to apply it.

## Recipes

- **The steps and the limits of a sweep are round,** such as 0.05, 10^-3 or 2^-40, not 0.23 or 10^2.4. If a round step doesn't divide the range, the lower limit stays, and the upper limit moves to a round value that the steps reach.
- **A sweep may start at a round value that is not valid,** such as 1 for an exponent that must be greater than 1. The formula's `is_param_tuple_valid` then rejects the combinations with that value.
- **A recipe may give a few test problems that are nearly the same,** because the selection of the benchmark suites picks test problems that differ from each other.

## Names and texts

- **The name of a formula follows the names of similar formulas in the catalog.** `PARAMETER_NAMES.md` gives the rules for the names of parameters.
- **The kind of a function is written "1st" or "2nd",** as in "Bessel function of the 1st kind".
- **The summary of a recipe says which behavior the recipe covers.** The reason for a parameter's range, if it needs one, is in that summary or in a presentation note, where a reader of the catalog sees it.
