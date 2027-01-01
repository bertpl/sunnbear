"""These tests cover mpmath's precomputed values, and the comparison of a formula with them:

- the comparison finds where the formula's error exceeds the limit;
- the values are stale after a change to their function, test problems, x-values or `is_compared_at_c_0_only`;
- writing the values to the files and reading them back leaves the values unchanged.
"""

import functools
import json
import math
from types import SimpleNamespace

import mpmath
import pytest

from sunnbear._core.benchmark import DEFAULT_N_BISECTION_FEVALS, compute_xtol_range
from sunnbear._core.problems.core import CRange
from tests.problems.helpers import mpmath_comparison, precomputed_mpmath_values
from tests.problems.helpers.example_formulas import ExampleCubic
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, MpmathValue
from tests.problems.helpers.precomputed_mpmath_values import (
    PrecomputedMpmathValues,
    load_precomputed_mpmath_values,
    write_precomputed_mpmath_values,
)


def _cubic_in_mpmath(x, c, p1):
    """Return the value of `ExampleCubic` in mpmath, or None at ``x = 1``."""
    if x == 1.0:
        return None
    else:
        return mpmath.mpf(x) ** 3 - p1 * mpmath.mpf(x) - c


def _function_of_x_in_mpmath(function, x, c, p1, *, factor=1.0):
    """Return ``factor*function(x)``."""
    return factor * function(mpmath.mpf(x))


def _make_nested_function(factor):
    """Return a nested function that holds `factor`."""

    def nested_function(x, c, p1):
        """Return ``factor*x``."""
        return factor * mpmath.mpf(x)

    return nested_function


def _make_spec(mpmath_function=_cubic_in_mpmath, x_values=(0.5, 1.0), **kwargs) -> MpmathComparisonSpec:
    """Return a spec that compares `ExampleCubic` at a few x-values."""
    return MpmathComparisonSpec(
        formula_number=ExampleCubic.number, mpmath_function=mpmath_function, x_values_at_each_c=x_values, **kwargs
    )


# ==================================================================================================
#  MpmathComparisonSpec
# ==================================================================================================
@pytest.mark.parametrize(
    "is_compared_at_c_0_only, c_range_or_reason, expected_c_values",
    [
        pytest.param(False, CRange(-0.1, 0.2), (0.0, -0.1, 0.2), id="both_ends_of_the_c_range"),
        pytest.param(False, "no sign change", (0.0,), id="no_c_range"),
        pytest.param(True, CRange(-0.1, 0.2), (0.0,), id="c_0_only"),
    ],
)
def test_the_values_of_c_are_0_and_both_ends_of_the_c_range(
    monkeypatch, is_compared_at_c_0_only, c_range_or_reason, expected_c_values
):
    """The values of ``c`` are 0 and both ends of the c-range, or only 0 if there is no c-range or
    `is_compared_at_c_0_only` is True."""
    # --- arrange ----------------------
    monkeypatch.setattr(mpmath_comparison, "c_range_or_rejection_reason", lambda _test_problem: c_range_or_reason)
    spec = _make_spec(is_compared_at_c_0_only=is_compared_at_c_0_only)

    # --- act / assert -----------------
    assert spec.compute_c_values(ExampleCubic().build_candidate((1.0,))) == expected_c_values


def test_mpmath_computes_values_at_each_x_in_the_interval_and_at_a_distance_dx(monkeypatch):
    """mpmath's values cover only the x-values inside the interval ``[-2, 2]`` of `ExampleCubic`, and hold None where
    there is nothing to compare. The value at a distance ``dx``, the smallest ``xtol`` of the benchmark, is taken at
    ``x + dx``, and at ``x - dx`` for x at the upper bound."""
    # --- arrange ----------------------
    monkeypatch.setattr(mpmath_comparison, "c_range_or_rejection_reason", lambda _test_problem: CRange(-0.125, 0.125))
    spec = _make_spec(x_values=(-2.5, 0.5, 1.0, 2.0, 2.5))
    dx, _ = compute_xtol_range(a=-2.0, b=2.0, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)

    # --- act --------------------------
    mpmath_values = spec.compute_mpmath_values(ExampleCubic().build_candidate((0.0,)))

    # --- assert -----------------------
    assert mpmath_values == tuple(
        MpmathValue(x, c, value, value_at_distance_dx)
        for c in (0.0, -0.125, 0.125)
        for x, value, value_at_distance_dx in (
            (0.5, 0.125 - c, float(mpmath.mpf(0.5 + dx) ** 3 - c)),
            (1.0, None, None),
            (2.0, 8.0 - c, float(mpmath.mpf(2.0 - dx) ** 3 - c)),
        )
    )


@pytest.mark.parametrize(
    "error, value_change_at_distance_dx, is_disagreement_expected",
    [
        pytest.param(0.9e-10, 0.0, False, id="within_the_relative_limit"),
        pytest.param(-1.1e-10, 0.0, True, id="over_the_relative_limit"),
        pytest.param(0.009, -0.01, False, id="within_the_change_at_distance_dx"),
        pytest.param(-0.011, 0.01, True, id="over_the_change_at_distance_dx"),
        pytest.param(math.nan, 0.01, True, id="nan"),
    ],
)
def test_the_formula_disagrees_where_its_error_exceeds_the_limit(
    error, value_change_at_distance_dx, is_disagreement_expected
):
    """The formula and mpmath disagree where the formula's error exceeds both 1e-10 times mpmath's value and the
    change of mpmath's value from ``x`` to the point at distance ``dx``."""
    # --- arrange ----------------------
    x, c, value = 1.0, 0.0, 1.0
    mpmath_values = [MpmathValue(x, c, value, value + value_change_at_distance_dx), MpmathValue(0.5, c, None, None)]
    # this object stands in for a test problem whose function has the given error
    test_problem = SimpleNamespace(xc_fun=lambda _x, _c: value + error)

    # --- act --------------------------
    disagreements = _make_spec().find_disagreements(test_problem, mpmath_values)

    # --- assert -----------------------
    assert disagreements == ([(x, c)] if is_disagreement_expected else [])


def test_the_hash_covers_the_code_and_the_values_that_a_function_holds():
    """Functions with other code, other bound arguments or another value of a closure variable have different hashes,
    and equal ones have the same hash."""
    # --- arrange ----------------------
    functions = [
        _cubic_in_mpmath,
        functools.partial(_function_of_x_in_mpmath, mpmath.coth),
        functools.partial(_function_of_x_in_mpmath, mpmath.csch),
        functools.partial(_function_of_x_in_mpmath, mpmath.csch, factor=2.0),
        functools.partial(_function_of_x_in_mpmath, functools.partial(mpmath.airyai, derivative=1)),
        functools.partial(_function_of_x_in_mpmath, lambda x: x + 1),
        functools.partial(_function_of_x_in_mpmath, lambda x: x + 2),
        _make_nested_function(1.0),
        _make_nested_function(2.0),
    ]

    # --- act --------------------------
    hashes = [_make_spec(function).mpmath_function_hash() for function in functions]

    # --- assert -----------------------
    assert len(set(hashes)) == len(functions)
    assert _make_spec(_make_nested_function(2.0)).mpmath_function_hash() == hashes[-1]


# ==================================================================================================
#  PrecomputedMpmathValues
# ==================================================================================================
@pytest.mark.parametrize(
    "spec, p1_values, is_stale_expected",
    [
        pytest.param(_make_spec(), [0.0, 1.0], False, id="unchanged"),
        pytest.param(_make_spec(x_values=(0.5, 1.0 + 1e-15)), [0.0, 1.0], False, id="x_rounded_differently"),
        pytest.param(_make_spec(mpmath_function=_make_nested_function(1.0)), [0.0, 1.0], True, id="other_function"),
        pytest.param(_make_spec(is_compared_at_c_0_only=True), [0.0, 1.0], True, id="c_0_only"),
        pytest.param(_make_spec(x_values=(0.5, 1.5)), [0.0, 1.0], True, id="other_x"),
        pytest.param(_make_spec(x_values=(0.5, 1.0, 1.5)), [0.0, 1.0], True, id="additional_x"),
        pytest.param(_make_spec(), [0.0], True, id="1_test_problem_fewer"),
        pytest.param(_make_spec(), [0.0, 0.5], True, id="other_test_problem"),
    ],
)
def test_values_are_stale_after_a_change_to_what_they_belong_to(monkeypatch, spec, p1_values, is_stale_expected):
    """Values are stale for another function, test problem, x-value or `is_compared_at_c_0_only`, but not for a rounding
    error."""
    # --- arrange ----------------------
    monkeypatch.setattr(mpmath_comparison, "c_range_or_rejection_reason", lambda _test_problem: CRange(-0.125, 0.125))
    formula = ExampleCubic()
    precomputed_values = PrecomputedMpmathValues.compute(
        _make_spec(), [formula.build_candidate((p1,)) for p1 in (0.0, 1.0)]
    )

    # --- act / assert -----------------
    test_problems = [formula.build_candidate((p1,)) for p1 in p1_values]
    assert precomputed_values.is_stale(spec, test_problems) is is_stale_expected


# ==================================================================================================
#  The files
# ==================================================================================================
@pytest.fixture
def json_texts_by_path(tmp_path, monkeypatch):
    """Let the functions of `precomputed_mpmath_values` read and write a copy of the files, and return the
    text of each JSON file by its path."""
    original_path = precomputed_mpmath_values._CATALOG_TESTS_PATH
    monkeypatch.setattr(precomputed_mpmath_values, "_CATALOG_TESTS_PATH", tmp_path)
    texts_by_path = {}
    for file_name in ("mpmath_comparison_specs.py", "precomputed_mpmath_values.json"):
        for path in original_path.rglob(file_name):
            copied_path = tmp_path / path.relative_to(original_path)
            copied_path.parent.mkdir(parents=True, exist_ok=True)
            copied_path.write_text(path.read_text())
            if path.suffix == ".json":
                texts_by_path[copied_path] = path.read_text()
    load_precomputed_mpmath_values.cache_clear()
    yield texts_by_path
    load_precomputed_mpmath_values.cache_clear()


def test_writing_the_values_that_were_read_gives_the_same_files(json_texts_by_path):
    """After all files are read and deleted, writing their values creates every file again, in the same place and with
    the same text."""
    # --- arrange ----------------------
    values_by_stable_id = load_precomputed_mpmath_values()
    for path in json_texts_by_path:
        path.unlink()

    # --- act --------------------------
    write_precomputed_mpmath_values(values_by_stable_id)

    # --- assert -----------------------
    assert {path: path.read_text() for path in json_texts_by_path} == json_texts_by_path


def test_writing_removes_the_other_formulas(json_texts_by_path):
    """After values of 1 formula are written, the files hold no other formula, and the file of every other family is
    gone."""
    # --- arrange ----------------------
    stable_id, values = next(iter(load_precomputed_mpmath_values().items()))

    # --- act --------------------------
    write_precomputed_mpmath_values({stable_id: values})

    # --- assert -----------------------
    assert load_precomputed_mpmath_values() == {stable_id: values}
    assert sum(path.exists() for path in json_texts_by_path) == 1


def test_a_value_is_read_as_the_float_that_was_written():
    """The JSON values give back None and every float, including the smallest float64 and a float that needs all
    digits."""
    # --- arrange ----------------------
    values = PrecomputedMpmathValues(
        mpmath_function_hash="0",
        is_compared_at_c_0_only=False,
        values_by_param_values={
            (0.1 + 0.2,): (MpmathValue(5e-324, 1.0 / 3.0, 1e22, -1.0), MpmathValue(0.5, 0.0, None, None))
        },
    )

    # --- act / assert -----------------
    json_text = precomputed_mpmath_values._format_json(values.to_json_values())
    assert PrecomputedMpmathValues.from_json_values(json.loads(json_text)) == values
