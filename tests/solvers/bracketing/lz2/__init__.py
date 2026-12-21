"""This package tests `LZ2`.

Published results:

- Le (1985), Tables 1 to 6, the columns "LZ2": reproduced, in ``test_paper.py``: 78 of the 86 evaluation counts
  exactly, 3 within 1, and 5 with a larger deviation of unknown cause, as the test data states.

  - A published count is the number of evaluations until the estimate lies within a tolerance of the true root, which
    is not the paper's own stopping criterion. The tests run a test-only subclass of `LZ2` that stops once its estimate
    lies within that tolerance.
  - The counts show a detail that the paper does not state: its program solves on the first half of the interval where
    that half brackets the root, and never evaluates ``f(b)`` there. `LZ2` evaluates both interval bounds, so the
    tests make that choice of the interval themselves.
  - The subclass also interpolates linearly where the parabola is nearly straight, as the paper does and `LZ2` does
    not.
- Le (1985), Table 7: not compared, because its problems have 1 starting x-value, and get their interval from a search
  procedure of another paper.
- Le (1985), the results of the other methods in Tables 1 to 7: not compared, because `LZ2` does not implement them.

Third-party published results:

- None.

Reference implementations:

- None: the paper publishes no code.
"""
