# Parameter names of the catalog's formulas

This guide gives the same name to the same kind of parameter across the catalog's formulas. It is indicative, not binding: a formula takes another name where that name reads better, and its docstring then says what the parameter is.

Check the parameters of the existing formulas too before you choose a name, because this guide doesn't list every name in use.

A parameter's name is part of a test problem's id, as in `f2.1.1.1[p=4,w=10^0.3]`. Renaming a parameter therefore changes the ids of its formula's test problems.

## Reserved names

- **`x` and `c`** are arguments of every formula: the point of evaluation, and the parameter that a benchmark varies per sample.
- **`f`** names the function itself, as in the display `f(x, c) = …` of every formula's presentation.
- **`a`, `b` and `c_scale`** are parameters of the formulas of category 1: the bounds of a formula's interval and the scale of its shift along x. The class docstring of `PublishedTestProblems` states their rules.
- **`a` and `b` also name the bounds of the interval when a formula outside category 1 takes its interval as a parameter**, as in `BernoulliPolynomial`. The class docstring of such a formula states which values `a` and `b` may take.
- **A Python keyword gets a trailing underscore**, as in `lambda_`.
- **The symbols $a$ and $b$ name only the bounds of an interval**, in every category; a catalog test checks that every parameter with these symbols is a bound.
- **A source's parameter whose symbol is $a$, $b$, $c$ or $u$ takes another symbol, and the name that spells that symbol**, such as `q` for the constant $a$ of `x^n - a`, `Ct` for a target concentration that the source calls $c$, and `uex` for an exhaust velocity that the source calls $u$; $u$ is the shifted variable of every formula of category 1. This rule is the one exception to rule 1 of the next section.

## Which names a formula uses

The first rule that applies gives the names:

1. **A published formula keeps the symbols of its source, and each parameter's name spells its symbol in ASCII.** The formulas of category 1 follow this rule:
   - a Greek letter is spelled by its name or a common short form, as `mu` for $\mu$ and `eps` for $\varepsilon$;
   - a subscript follows a Latin letter with no underscore, as `x1` for $x_1$ and `pCO2` for $p_{\mathrm{CO_2}}$, and the name of a Greek letter with one, as `rho_f` for $\rho_f$;
   - a superscript written as a word follows an underscore, as `x_star` for $x^*$.
2. **A named function keeps the parameter names of its reference**, written in ASCII, such as `mu` and `sigma` for a normal distribution, or `nu` for degrees of freedom.
3. **Any other parameter takes its name from the table below.**

| name | meaning | example |
|---|---|---|
| `n` | a count: the terms of a sum, the pieces of a function, the degree of a named polynomial | `x^2 + x^4 + ... + x^(2*n)` |
| `p` | a power, integer or not | `x^p` |
| `q` | the ratio of 2 consecutive terms of a geometric sequence | the scales `q^(i-1)` of the steps of a recursion |
| `s` | a scale of x: a steepness or a frequency | `tanh(s*x)`, `sin(s*x)` |
| `w` | a weight: the coefficient of a term | `x + w*(x^p - 1)` |
| `m` | a slope | `m*x + (1 - m)*x^p` |
| `d` | a distance: how far a pole, a kink or the edge of the domain lies from a reference point | `sqrt(x + 1 + d)` |
| `x0` | the location of a feature on the x-axis | a step at `x0` |
| `r` | the location of the root on the x-axis at `c = 0` | `p(x - c) - p(r)`, a density shifted down by its value at `r` |
| `y0` | a reference value on the y-axis, from which a distance `d` is measured | the level `y0 + d`, a distance `d` above a plateau at `y0` |
| `eps` | the size of a small perturbation | `x + eps*sin(x/eps)` |

## Further rules

- **A second parameter of the same kind gets a number:** `s1` and `s2`, `w1` and `w2`.
- **Where no name of the table fits, use a short word** that says what the parameter is, such as `steepness`. A numbered placeholder such as `p1` for "the first parameter" says nothing.
- **A parameter's LaTeX symbol is 1 letter, Latin or Greek, with an optional subscript,** even where its name is a word: a word as a symbol reads as a product of letters in a formula's display.
- **A parameter whose symbol does not say what the parameter is gets a `meaning`** in its `ParamPresentation`, as a line's slope `m` does.
- **A coefficient is `w`, never `c1` or `c2`.** Beside `c` and `c_scale`, such a name reads as a value of `c`.
- **A power is `p`, never `e`.** In a formula's text, `e` reads as Euler's number.
- **Counts and powers come first in `param_names`**, then the other parameters, so that an id starts with the parameter that changes the formula's structure.
