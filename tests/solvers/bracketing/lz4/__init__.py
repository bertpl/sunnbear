"""This package tests `LZ4`.

Published results:

- Le (1985), Tables II to VII, the columns "LZ4": reproduced, in ``test_paper.py``: 76 of the 86 evaluation counts
  exactly, 8 within 1, and 2 with a larger deviation that has a known cause; the test data states why each deviates.

  - The paper's runs stop by its own tolerance functions, so the tests run a test-only subclass of `LZ4` with those
    tolerance functions and the paper's stopping criterion and return value.
  - The counts show that the paper's program starts differently from the paper's text: where ``a`` and the interval's
    midpoint bracket the root, the program solves on that half of the interval, and never evaluates ``f(b)``. `LZ4`
    follows the text, so the tests make that choice of the interval themselves. On the whole interval, the paper's
    text reproduces only 24 of the 86 counts.
- Le (1985), Table I, the column "LZ4": reproduced, in ``test_paper.py``: the 3 iterates of the third-order step, to
  the 5 decimals that the paper prints.
- Le (1985), Table VIII: not compared, because its problems have 1 starting x-value, and get their interval from a
  search procedure of another paper.
- Le (1985), the results of the other methods in Tables I to VIII: not compared, because `LZ4` does not implement them.

Third-party published results:

- None.

Reference implementations:

- None: the paper publishes no code.
"""
