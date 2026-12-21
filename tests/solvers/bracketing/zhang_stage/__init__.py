"""This package tests `ZhangStage`.

Published results:

- Zhang (2011), Table 1, the column "The new method": the intervals after the start and after each of the first 4
  iterations are reproduced to all printed digits, in ``test_paper.py``.

  - The paper's text starts the solve on ``[-4, 4]``, which reproduces none of the intervals; the table starts it on
    ``[0, 4]``, which the tests use, as Stage (2013) does.
  - The interval after the fifth iteration is not reproduced: the last interpolated x-value lies only 2e-9 from the
    root, so the last digits of ``f`` decide on which side of the root that x-value lies, and therefore which part of
    the interval is kept.
- Stage (2013), sections 3.6, 3.7 and 3.11: 3 statements about the method are reproduced, in ``test_paper.py``.
- Stage (2013), Figures 1 to 11: not compared, because they plot errors against evaluation counts, and give no
  numbers.

Third-party published results:

- None.

Reference implementations:

- None: neither paper publishes code.
"""
