# Overflow and underflow

This document says how sunnbear deals with overflow and underflow in float64, in its solvers and in its test problems.

## 1. Overflow and underflow are not symmetrical

- **Overflow** (above about 10^308) gives a value that is not finite. **Underflow** (below about 10^-308, with full precision) ends in 0, which is finite.
- **Very large values of |f| are less fundamental** in root-finding test problems than very small ones. Values close to 0 are always present, and some typical difficulties, such as flat roots or roots of a higher multiplicity, inevitably lead to very small |f|.

## 2. Solvers

- **We implement a solver faithfully, and don't fix its sensitivity to overflow or underflow,** because that sensitivity is part of the method as its source describes it. Section IV.b of `SOLVER_IMPLEMENTATIONS.md` has the rules that follow from this, and their exceptions (such as product-free sign checks).

## 3. Test problems

### 3.1. Overflow and underflow in a solver

- **The design of a test problem can't guarantee that no solver overflows or underflows.** These examples all have |f| at most 10^150:
  - **Slopes:** a slope also depends on the width of the interval, so on a narrow interval it can be very large even if |f| is relatively modest. A difference of 10^100 over a width of 10^-10 is a slope of 10^110.
  - **Cubes:** some solvers compute the cube of a value, not just a product or a square. The cube of 10^110 overflows, and the cube of 10^-110 becomes 0.
  - **Ratios:** some solvers divide 1 function value by another. 10^150 divided by 10^-160 overflows, and values close to 0 are always present.
- **So we don't attempt it.** We don't consciously avoid such failures, and don't consciously target them. A solver's exception is caught, and a failed solve counts as if it spent its whole evaluation budget.

### 3.2. Overflow of `f`

- **|f| is at most 10^150 over the entire interval, for every `c` of the c-range** (`HIGHEST_ABS_FUNCTION_VALUE`). The limit is a safety net against test problems that are not well-defined, due to `f(x)` overflowing somewhere in the interval. That certain solvers also overflow less often is a side effect, not the goal.
- **The limit lies far below the largest float64 value,** about 10^308, to keep a margin. The limit is no guarantee: we can check |f| only at a limited number of x-values, and some functions are locally so steep that |f| is much larger between them. The exact value is a choice: 10^150 is about half of float64's range in powers of 10, and the other half is the margin.

### 3.3. Underflow of `f`

- **In general, |f| has no lower limit,** because a value that underflows to 0 is still finite, so the test problem stays well-defined, with the exception mentioned in the next bullet.
- **Underflow must not make `f` exactly 0 over a wide stretch of x-values, for any `c` of the c-range.** Such a stretch is a wide root: a solver can land on it by chance and finish early, so test problems are no longer comparable. `FORMULA_DESIGN.md` says how a formula prevents such a stretch, and candidate validation rejects a test problem that has one.
