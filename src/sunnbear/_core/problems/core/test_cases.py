"""FormulaTestCase: a formula's self-declared test cases.

A concrete `Formula` lists `test_cases` — one `FormulaTestCase` per behavior worth checking, built via
`FormulaTestCase.value` / `.invalid` / `.interval_bounds`. A single generic test runs every registered
formula's `test_cases`, and the kinds of test case together cover:

- `parametrized_fun`, through `value`;
- both sides of `check_param_tuple_validity`: `value` checks that it accepts a tuple, and `invalid` that it rejects one;
- `interval_bounds`, through `interval_bounds`.

The branch-coverage gate then fails on any formula line that no test case reaches.

Parameters are given by name (`{"p1": 0.0}`) and resolved to positional order against the formula's
`param_names` when a case runs.
"""

from dataclasses import dataclass

# The defaults are loose enough for the ~1-ulp jit-vs-Python gap but tight enough to catch a real
# error; atol matters near a root, where `expected` is 0 and a relative tolerance says nothing.
DEFAULT_RTOL = 1e-12
DEFAULT_ATOL = 1e-12


class FormulaTestCase:
    """One self-declared behavior of a formula. Build via the factory classmethods, never directly."""

    @classmethod
    def value(
        cls,
        *,
        params: dict[str, float],
        x: float,
        c: float,
        expected: float,
        rtol: float = DEFAULT_RTOL,
        atol: float = DEFAULT_ATOL,
    ) -> "FormulaTestCase":
        """`f(x, c, *params)` must equal `expected`, or be NaN where `expected` is NaN (and `params` must be valid)."""
        return ValueTestCase(params, x, c, expected, rtol, atol)

    @classmethod
    def invalid(cls, *, params: dict[str, float]) -> "FormulaTestCase":
        """`check_param_tuple_validity(*params)` must reject `params`.

        A shipped formula's invalid test cases must together violate each condition in its `param_conditions`.
        """
        return InvalidTestCase(params)

    @classmethod
    def interval_bounds(
        cls,
        *,
        params: dict[str, float],
        expected: tuple[float, float],
        rtol: float = DEFAULT_RTOL,
        atol: float = DEFAULT_ATOL,
    ) -> "FormulaTestCase":
        """`interval_bounds(*params)` must equal `expected` within `(rtol, atol)`."""
        return IntervalBoundsTestCase(params, expected, rtol, atol)


@dataclass(frozen=True)
class ValueTestCase(FormulaTestCase):
    """A point check: `f(x, c, *params)` equals `expected` within `(rtol, atol)`."""

    params: dict[str, float]
    x: float
    c: float
    expected: float
    rtol: float
    atol: float


@dataclass(frozen=True)
class InvalidTestCase(FormulaTestCase):
    """A validity check: `check_param_tuple_validity(*params)` rejects `params`."""

    params: dict[str, float]


@dataclass(frozen=True)
class IntervalBoundsTestCase(FormulaTestCase):
    """An interval-bounds check: `interval_bounds(*params)` equals `expected` within `(rtol, atol)`."""

    params: dict[str, float]
    expected: tuple[float, float]
    rtol: float
    atol: float
