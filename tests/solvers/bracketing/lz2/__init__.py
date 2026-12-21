"""This package tests `LZ2`.

Published results:

- Le (1985), Tables 1 to 6, the columns "LZ2": reproduced, in ``test_paper.py``: 79 of the 86 evaluation counts
  exactly, 2 within 1, and 5 with a larger deviation of unknown cause, as the test data states.

  - A published count is the number of evaluations until the estimate lies within a tolerance of the true root, which
    is not the paper's own stopping criterion. The tests run a test-only subclass of `LZ2` that stops there.
  - The counts show 2 details of the paper's program that the paper does not state, and the subclass follows both. The
    program solves on the first half of the interval where that half brackets the root, and never evaluates ``f(b)``
    there; and it computes the parabola's root with the textbook formula, with ``x`` measured from ``x2``.
  - `LZ2` itself evaluates both interval bounds, and computes that root in another form; ``test_parabola_root.py``
    tests that form.
- Le (1985), Table 7: not compared, because its problems have 1 starting x-value, and get their interval from a search
  procedure of another paper.
- Le (1985), the results of the other methods in Tables 1 to 7: not compared, because `LZ2` does not implement them.

Third-party published results:

- None.

Reference implementations:

- None: the paper publishes no code.
"""
