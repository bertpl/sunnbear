"""mpmath's precomputed values are stale after a change to their function, test problems, x-values or values of ``c``,
and writing the values to the files and reading them back leaves the values unchanged."""

import functools
import json

import mpmath
import pytest

from tests.problems.helpers import precomputed_mpmath_values
from tests.problems.helpers.example_formulas import ExampleCubic
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, MpmathValue
from tests.problems.helpers.precomputed_mpmath_values import (
    PrecomputedMpmathValues,
    load_precomputed_mpmath_values,
    write_precomputed_mpmath_values,
)


def _cubic_in_mpmath(x, c, p1):
    """Return the value of `ExampleCubic` in mpmath, or None at ``x = 2``."""
    if x == 2.0:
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


def _make_spec(mpmath_function=_cubic_in_mpmath, c_values=(0.0, 0.1), x_values=(0.5, 2.0)) -> MpmathComparisonSpec:
    """Return a spec that compares `ExampleCubic` at a few x-values and values of ``c``."""
    return MpmathComparisonSpec(
        formula_number=ExampleCubic.number,
        mpmath_function=mpmath_function,
        c_values=c_values,
        x_values_at_each_c=x_values,
        rel_tolerance=1e-15,
    )


# ==================================================================================================
#  MpmathComparisonSpec
# ==================================================================================================
def test_the_formula_is_compared_with_the_given_values():
    """The values of mpmath include None where there is nothing to compare, and a wrong value gives a disagreement."""
    # --- arrange ----------------------
    spec = _make_spec()
    test_problem = ExampleCubic().build_candidate((1.0,))

    # --- act --------------------------
    mpmath_values = spec.compute_mpmath_values(test_problem)
    wrong_value = mpmath_values[0]._replace(value=0.1)

    # --- assert -----------------------
    assert [(x, c) for x, c, _ in mpmath_values] == [(0.5, 0.0), (2.0, 0.0), (0.5, 0.1), (2.0, 0.1)]
    assert [value is None for _, _, value in mpmath_values] == [False, True, False, True]
    assert spec.find_disagreements(test_problem, mpmath_values) == []
    assert spec.find_disagreements(test_problem, [wrong_value, *mpmath_values[1:]]) == [(0.5, 0.0)]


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
        pytest.param(_make_spec(c_values=(0.0, 0.1 * (1 + 1e-15))), [0.0, 1.0], False, id="c_rounded_differently"),
        pytest.param(_make_spec(x_values=(0.5, 2.0 * (1 + 1e-15))), [0.0, 1.0], False, id="x_rounded_differently"),
        pytest.param(_make_spec(mpmath_function=_make_nested_function(1.0)), [0.0, 1.0], True, id="other_function"),
        pytest.param(_make_spec(c_values=(0.0, 0.2)), [0.0, 1.0], True, id="other_c"),
        pytest.param(_make_spec(x_values=(0.5, 2.5)), [0.0, 1.0], True, id="other_x"),
        pytest.param(_make_spec(x_values=(0.5, 2.0, 2.5)), [0.0, 1.0], True, id="additional_x"),
        pytest.param(_make_spec(), [0.0], True, id="1_test_problem_fewer"),
        pytest.param(_make_spec(), [0.0, 0.5], True, id="other_test_problem"),
    ],
)
def test_values_are_stale_after_a_change_to_what_they_belong_to(spec, p1_values, is_stale_expected):
    """Values are stale for another function, test problem, x-value or value of ``c``, but not for a rounding error."""
    # --- arrange ----------------------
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
        values_by_param_values={(0.1 + 0.2,): (MpmathValue(5e-324, 1.0 / 3.0, 1e22), MpmathValue(0.5, 0.0, None))},
    )

    # --- act / assert -----------------
    json_text = precomputed_mpmath_values._format_json(values.to_json_values())
    assert PrecomputedMpmathValues.from_json_values(json.loads(json_text)) == values
