"""`ROUGH_FORMULA_NUMBERS` lists the shipped formulas that `follows_effect_of_c` cannot check, because at every test
problem their functions are too rough for the check's finite differences.

A function is rough here when it has a structure finer than the smallest step sizes of `follows_effect_of_c`, across
its interval or next to some of that check's x-values:

- a sum of waves up to a frequency of about 2^40;
- a singular function;
- an oscillation whose frequency grows without bound.

The check's central differences in x and in ``c`` then take different steps across that structure, so they disagree
even where the formula shifts x by ``c`` itself, or are too small for the check to judge wherever the function is
flat, as a singular function is almost everywhere.

The Weierstrass, Takagi-Landsberg and Cantor functions are not in the list, although most of their test problems are
rough: `follows_effect_of_c` confirms them at their smooth test problems, which have few terms or steps.

The formulas of the list are tested in 2 test modules:

- the catalog's test of how a formula applies ``c`` skips them, and checks that `follows_effect_of_c` does not confirm
  any of them;
- the tests of their family check that ``f(x, c)`` equals ``f(x - c, 0)`` bit for bit.

Each of the 2 test modules asserts that the formulas that it tests include every formula of `ROUGH_FORMULA_NUMBERS`.
"""

ROUGH_FORMULA_NUMBERS = frozenset({(2, 16, 5), (2, 16, 6), (2, 16, 11)})
