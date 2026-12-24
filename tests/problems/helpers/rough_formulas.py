"""`ROUGH_FORMULA_NUMBERS` lists the shipped formulas whose functions are too rough for the finite differences of
`follows_effect_of_c`.

A function is rough here when it has a structure finer than the smallest step sizes of `follows_effect_of_c`, across
its interval or next to some of that check's x-values:

- a sum of waves up to a frequency of about 2^40;
- a singular function;
- an oscillation whose frequency grows without bound.

The check's central differences in x and in ``c`` then take different steps across that structure, so they disagree
even where the formula shifts x by ``c`` itself, or are too small for the check to judge wherever the function is
flat, as a singular function is almost everywhere.

The catalog's test of how a formula applies ``c`` skips these formulas and checks that `follows_effect_of_c` does not
confirm any of them; the tests of their family check instead that ``f(x, c)`` equals ``f(x - c, 0)`` bit for bit.
Each of those 2 test modules asserts that the formulas it tests include every formula of `ROUGH_FORMULA_NUMBERS`.
"""

ROUGH_FORMULA_NUMBERS = frozenset({(2, 11, 1), (2, 11, 3), (2, 11, 4), (2, 11, 5), (2, 11, 6), (2, 11, 11)})
