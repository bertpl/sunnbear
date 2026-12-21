"""This package tests `LZ3`.

Published results:

- Le (1985), Tables 1 to 6, the columns "LZ3": reproduced, in ``test_paper.py``: 81 of the 86 evaluation counts
  exactly, 2 within 1, and 3 with a larger deviation, as the test data states. The count depends on rounding for 2 of
  those 3; the cause of the other one is unknown.

  - A published count is the number of evaluations until the estimate, which is the interval bound with the smaller
    ``|f|``, lies within a tolerance of the true root. The paper's own stopping criterion is different.
  - The tests run a test-only subclass of `LZ3` that stops once its estimate lies within that tolerance.
  - The counts show a detail that the paper does not state: where ``f`` has opposite signs at the bounds of the first
    half of the interval, the paper's program solves on that half, and never evaluates ``f`` at the
    upper bound of the whole interval.
  - `LZ3` evaluates both bounds of the interval that it receives, so the tests select that half before they call `LZ3`.
  - The subclass also uses the paper's minimum distance ``delta_0`` from the interval bounds.
- Le (1985), Table 7: not compared, because its problems have 1 starting x-value, and get their interval from a search
  procedure of another paper.
- Le (1985), the results of the other methods in Tables 1 to 7: not compared, because `LZ3` does not implement them.

Third-party published results:

- None.

Reference implementations:

- None: the paper publishes no code.
"""
