"""This module re-exports `TestProblem`, its id `ProblemId`, its `CRange`, and the callable types `XFun` and `XCFun`.

- `TestProblem` holds a formula with its parameter values, its interval and the range of its parameter `c`;
- `CRange` is the range of `c` within which the benchmark samples a test problem;
- `ProblemId` identifies a test problem by its formula number and its named parameter values;
- `XFun` is the return type of `TestProblem.build_x_fun`, `f(x)` at a fixed `c`; `XCFun` is the type of
  `TestProblem.xc_fun`, `f(x, c)`.

How test problems are built from formulas is described in the docstring of the implementation package,
`sunnbear._core.problems.core`.
"""

from ._core.problems import CRange, ProblemId, TestProblem, XCFun, XFun

__all__ = ["CRange", "ProblemId", "TestProblem", "XCFun", "XFun"]
