# Formula design

These guidelines cover the design of a formula and its recipes, in the standard function families (category 2) and the purpose-built functions (category 3). Category 1 reproduces published test problems as they are, so the guidelines don't apply to it.

A recipe generates the parameter values of a formula, often as a sweep, which runs from a lower to an upper limit in steps. Each combination of values is a parameter tuple, and gives a test problem.

New formulas and recipes follow these guidelines, unless their docstring says why not. A recipe in the catalog whose sweep has a step or a limit that is not round is no example to follow.

## The form of a formula

- **The argument `c` of a formula `f(x, c)` varies a solver's trajectory,** the sequence of x-values at which the solver evaluates `f`. Each solve of a test problem in a benchmark uses a different value of `c`, which usually shifts the function along the x-axis. `c` doesn't have to change how difficult the test problem is.
- **A formula has no scale parameter for x.** The solver's tolerance `xtol` is a fixed fraction of the interval's width, so scaling x together with the interval gives the same test problem.
- **The float64 computation of a formula is the single source of truth,** because it is what sunnbear offers and what a solver sees. The LaTeX expression is given for information.
  - The expression shows the more readable form of the formula, which is usually the mathematical formula that it comes from.
  - The computation follows the expression as faithfully and accurately as possible, on a best-effort basis, without guarantees.
  - **The error of the computation is limited, wherever mpmath can compute the formula.** This holds for every x of the interval `[a, b]` and every `c` of the c-range:

    ```text
    |f(x) - f_exact(x)| <= max(1e-10*|f_exact(x)|, |f_exact(x + dx) - f_exact(x)|)

    f        the formula as computed in float64
    f_exact  its exact value, as computed with mpmath
    dx       the smallest xtol of the benchmark, about 2^-39*(b - a);  where x + dx > b, x - dx replaces x + dx
    ```

    Farther than `dx` from a root, `sign(f(x)) = sign(f_exact(x))` also holds.
  - If the computation differs conceptually from the expression, for example to avoid cancellation, a presentation note says so.
- **As computed in float64, `f` can be exactly 0 on a whole stretch of x-values, also where its expression has a single root, or none.** That is fine if the stretch is narrow enough to pass validation (zero width checks, bisection exact-iteration-count checks). A solver can land on a wider one by chance and finish early, so test problems are no longer comparable. Such a stretch is prevented according to its cause:
  - **The expression itself is 0 there,** such as ReLU left of its bend: the formula subtracts a level, so that `f` is not 0 on that stretch.
  - **Cancellation next to a root:** `f` is computed in a form that doesn't cancel there. An error of a few units in the last place at the floats directly next to the root is acceptable.
  - **Underflow around an isolated root of the expression:** the formula adds `tiny_linear_term`.
    - The term is the x-value minus the root, times a tiny slope, so it changes sign at the root. It keeps `f` from being exactly 0 on the band around the root, and is too small to matter outside the band.
    - A formula that needs the term adds it at all of its parameter values.
    - If a formula leaves the term out where a reader would expect it, a presentation note says why. The catalog shows that note with the formula.
  - **Underflow on any other stretch,** such as a tail: a parameter condition keeps |f| at or above 2^-1000, a round value with some margin above the subnormal values, which lie below 2^-1022. `tiny_linear_term` would exceed |f| there, and change the function.
  - **The end of a recipe's range alone never prevents it,** because a later change of the recipe could pass that end unnoticed.
- **`f` is finite at every x of the interval, for every `c` of the c-range.** Validation evaluates `f` at some x-values only, so it can miss an x at which `f` is infinite or NaN. Check these places:
  - **The root:** a formula that divides by the offset from the root, or sums a series in it, can return NaN exactly at the root.
  - **A pole:** it may lie inside the interval, also when `c` moves it there, as long as no x gives Inf or NaN.
- **A function minus its value at the root shows both values in the expression.** The display is `f(x, c) = F(x - c) - F(r)`, where `F` is the known function itself. `F(r)` does not depend on `c`, so the root is the same point of the curve of `F` for every `c`, and only its place on the x-axis moves, to `r + c`.
- **A level is shown in the expression, not in the definition of the function.** A level is a constant that the formula subtracts from a known function. The display is `f(x, c) = F(x - c) - d`, where `F` is the known function itself. A reader then sees that `f` is this function minus a level.
- **`u` is the x-value after `c` is applied, and `Δ` is the offset from the root.** The expression has `x - c` written out if `c` only shifts x and x occurs once. Otherwise it uses `u`, with its definition below it.
- **A small function that several formulas use is a shared function,** such as the signed power. It has 1 implementation in `math_functions`, and 1 declaration of its notation in `shared_function_presentations`.

## Difficulty

- **A formula neither avoids nor targets a solver's failure in float64 on purpose.** `OVERFLOW_AND_UNDERFLOW.md` says why such failures are accepted.
- **The search for the c-range keeps |f| at or below 10^150 at both bounds of the interval, for every c.** A formula therefore needs an upper limit of its own only where |f| can be larger inside the interval. |f| has no lower limit, except to prevent a stretch where `f` is exactly 0, and there is no limit on how far 2 values lie apart.
- **A condition limits the quantity that matters, not a value derived from it.** For example, if |f| is at most `2*e^w` for a parameter `w`, the condition reads `|f| <= 2*e^w <= 10^150`, in its text and in its code, not `w <= 344.7`. A reader then sees what is limited, and why.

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
