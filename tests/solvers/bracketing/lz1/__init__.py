"""This package tests `LZ1`.

Published results:

- Le (1985), Tables 1 to 6, the columns "LZ1": reproduced, in ``test_paper.py``: 67 of the 86 evaluation counts
  exactly, 16 within 1, and 3 with a larger deviation, as the test data states. The underflow of the paper's computer
  explains 1 of those 3; the cause of the other 2 is unknown.

  - The paper states that it chose each result such that the final estimate lies within a tolerance of the true root.
    It does not state its values of ``eps_y``, the tolerance on function values.
  - The tests run a test-only subclass of `LZ1` with the paper's own stopping criterion, and set ``eps_y`` to the
    largest power of 10 for which the final estimate lies within the tolerance of the root.
  - The counts show a detail that the paper does not state: where ``f`` has opposite signs at the bounds of the first
    half of the interval, the paper's program solves on that half, and never evaluates ``f(b)``.
  - `LZ1` evaluates both bounds of the interval that it receives, so the tests select that half before they call `LZ1`.
    The first cushion interpolation, the step past the parabola's root, still uses the midpoint of the whole interval.
  - The subclass also uses the paper's smallest step ``delta_0``, and interpolates linearly where the parabola is
    nearly straight, as the paper does and `LZ1` does not.
- Le (1985), Table 7: not compared, because its problems have 1 starting x-value, and get their interval from a search
  procedure of another paper.
- Le (1985), the results of the other methods in Tables 1 to 7: not compared, because `LZ1` does not implement them.

Third-party published results:

- None.

Reference implementations:

- None: the paper publishes no code.
"""
