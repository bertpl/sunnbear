# Formula design

This document states the rules for designing a formula of the standard function families (category 2) or of the purpose-built functions (category 3), and its recipes. A recipe generates parameter values, and each combination of values gives a test problem. Category 1 reproduces published test problems as they are, so these rules don't apply to it.

New formulas and recipes follow the rules. Some older recipes don't yet: their sweeps have a step or a limit that is not round.

## The form of a formula

- **`c` varies a solver's trajectory.** Every solve of a test problem in a benchmark takes another `c`, which usually shifts x. `c` doesn't have to change how difficult the test problem is.
- **A formula has no scale parameter for x.** The solver's tolerance `xtol` is a fixed fraction of the interval's width, so scaling x together with the interval gives the same test problem.
- **`f` is computed without cancellation next to its root.** Cancellation can make `f` exactly 0 on a band of x-values around the root, and a solver that evaluates `f` inside that band stops there by chance. An error of a few units in the last place at the floats directly next to the root is acceptable.
- **A formula adds `tiny_linear_term` only if float64 makes `f` exactly 0 on a band around a single root.** It then adds the term at all of its parameter values. Where a reader would expect the term and a formula has none, a presentation note says why.
- **A small function that several formulas use is a shared function,** such as the signed power. It has 1 implementation in `math_functions`, and 1 declaration of its notation in `shared_function_presentations`.

## Difficulty

- **A test problem is difficult because of the shape of `f`, never because a solver breaks down in float64.** Some solvers divide 1 function value by another. If 2 values lie too many decades apart, the quotient overflows, and the failed solve says nothing about the solver's method.
- **A formula that limits its parameters for this reason takes the limit from `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`.**

## Recipes

- **The steps and the limits of a sweep are round,** such as 0.05, 10^-3 or 2^-40, not 0.23 or 10^2.4. If a round step doesn't divide the range, the lower limit stays, and the upper limit moves to a round value.
- **A sweep may start at a round value that is not valid,** such as a power of 1 where the formula needs more than 1. The formula's parameter condition drops the combinations with that value.
- **A recipe may give a few test problems that are nearly the same,** because the selection of the benchmark suites picks test problems that differ from each other.

## Names and texts

- **The name of a formula follows the names of similar formulas in the catalog.** `PARAMETER_NAMES.md` gives the rules for the names of parameters.
- **The kind of a function is written "1st" or "2nd",** as in "Bessel function of the 1st kind".
- **The description of a recipe says which behavior the recipe covers.** The reason for a parameter's range, if it needs one, is in that description or in a presentation note, where a reader of the catalog sees it.
